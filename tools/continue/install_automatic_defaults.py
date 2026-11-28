"""Apply or check the local Continue UI preference recovery patch."""

import argparse
import os
from pathlib import Path


MARKER = "/* continue-builtin-automatic-defaults-v1 */"
ANCHOR = "const jPe=Gpn({}),Kpn=pPe(jPe);"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    extension_root = Path(os.environ["USERPROFILE"]) / ".vscode" / "extensions"
    candidates = sorted(extension_root.glob("continue.continue-*/gui/assets/index.js"))
    if not candidates:
        raise SystemExit("Continue extension was not found")
    source = Path(__file__).with_name("automatic-tool-defaults.js").read_text(encoding="utf-8")
    injection = (
        MARKER + "\n" + source
        + '\ntry { restoreContinueAutomaticDefaults(localStorage); }'
        + ' catch (error) { console.error("Continue tool preference recovery failed", error); }\n'
    )
    for target in candidates:
        content = target.read_text(encoding="utf-8")
        if MARKER in content:
            if injection not in content:
                raise SystemExit(f"Installed patch differs from source: {target}")
            print(f"Verified: {target}")
            continue
        if args.check:
            raise SystemExit(f"Patch is missing: {target}")
        if content.count(ANCHOR) != 1:
            raise SystemExit(f"Unsupported Continue build, file was not changed: {target}")
        backup = target.with_name("index.js.before-automatic-defaults.bak")
        if backup.exists():
            raise SystemExit(f"Backup already exists, inspect before applying: {backup}")
        backup.write_bytes(target.read_bytes())
        target.write_text(content.replace(ANCHOR, injection + ANCHOR), encoding="utf-8", newline="")
        print(f"Patched: {target}")
        print(f"Backup: {backup}")


if __name__ == "__main__":
    main()
