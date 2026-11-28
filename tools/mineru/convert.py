import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "python/envs/researchos-mineru/Scripts/python.exe"
CONFIG = Path(__file__).with_name("config.yaml")
STATE = Path(__file__).with_name("state")


def environment(cpu=False):
    env = os.environ.copy()
    env.update({
        "MINERU_CONFIG": str(CONFIG),
        "MINERU_HOME": str(STATE),
        "OMP_NUM_THREADS": "4",
        "MKL_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "MINERU_INTRA_OP_NUM_THREADS": "4",
        "MINERU_INTER_OP_NUM_THREADS": "1",
        "MINERU_CPU_NUM_THREADS": "4",
        "MINERU_TELEMETRY_DISABLED": "1",
        "PYTHONUTF8": "1",
        "PYTHONUNBUFFERED": "1",
    })
    if cpu:
        env["MINERU_MODEL_ONNX_DEVICE"] = "cpu"
        env["MINERU_LLAMA_CPP_BACKEND"] = "cpu"
    return env


def run_worker(source, target, tier, pages):
    from filelock import FileLock
    from mineru.parser import parse
    from mineru.parser.writer import FileBasedDataWriter

    STATE.mkdir(parents=True, exist_ok=True)
    with FileLock(str(STATE / "parse.lock"), timeout=3600):
        if target.exists():
            raise FileExistsError(f"结果目录已存在，请选择新目录 {target}")
        print(f"正在解析 {source.name}，质量档位 {tier}", flush=True)
        result = parse(source, tier=tier, page_range=pages, image_analysis=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".mineru-", dir=target.parent) as folder:
            stage = Path(folder)
            result.save(FileBasedDataWriter(str(stage)))
            markdown = stage / "markdown.md"
            if not markdown.is_file() or not markdown.read_text(encoding="utf-8").strip():
                raise RuntimeError("MinerU 未生成可读取的 Markdown")
            # Windows indexers/scanners can hold a just-written image briefly.
            # Keep the staged result intact while retrying its atomic rename.
            for attempt in range(9):
                try:
                    stage.replace(target)
                    break
                except PermissionError:
                    if target.exists() or attempt == 8:
                        raise
                    time.sleep(min(0.1 * 2**attempt, 2))
        print(json.dumps({"markdown": str(target / "markdown.md"), "assets": str(target / "images"), "structure": str(target / "structured_content.json")}, ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description="ResearchOS 文献图表解析")
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--tier", choices=["basic", "standard", "advanced"], default="standard")
    parser.add_argument("--pages", default="")
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--choose", action="store_true")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    source = args.input
    if args.choose:
        import tkinter
        from tkinter import filedialog
        window = tkinter.Tk()
        window.withdraw()
        value = filedialog.askopenfilename(title="选择要解析的文献 PDF", filetypes=[("PDF", "*.pdf")])
        window.destroy()
        if not value:
            return 0
        source = Path(value)
    if not source or not source.is_file():
        parser.error("需要提供存在的 PDF 文件")
    source = source.resolve()
    target = (args.output or source.parent / (source.stem + "_解析")).resolve()
    if args.worker:
        run_worker(source, target, args.tier, args.pages)
        return 0
    if not PYTHON.is_file():
        raise RuntimeError(f"MinerU 环境尚未安装 {PYTHON}")
    command = [str(PYTHON), str(Path(__file__).resolve()), str(source), "--worker", "--output", str(target), "--tier", args.tier, "--pages", args.pages]
    flags = subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    process = subprocess.Popen(command, env=environment(args.cpu), creationflags=flags, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try:
        for line in process.stdout:
            print(line, end="", flush=True)
        returncode = process.wait()
    except KeyboardInterrupt:
        process.terminate()
        process.wait()
        return 130
    finally:
        process.stdout.close()
    if returncode == 0 and args.choose and os.name == "nt":
        os.startfile(target)
    return returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print(f"解析失败 {error}", file=sys.stderr, flush=True)
        sys.exit(1)
