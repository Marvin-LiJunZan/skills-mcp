#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Multi-Model Parallel Swarm MCP Server
=====================================
Zero-dependency JSON-RPC 2.0 stdio MCP server that dispatches sub-tasks or
multi-perspective council reviews in parallel across all 7 local provider
routes on http://127.0.0.1:8300.
"""

import asyncio
import json
import sys
import time
from typing import Any, Dict, List, Optional

import aiohttp

if sys.platform == "win32":
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROUTER_BASE = "http://127.0.0.1:8300"

WORKER_PRESETS: Dict[str, Dict[str, str]] = {
    "codex": {
        "route": "codex",
        "model": "gpt-6.1-sol",
        "desc": "OpenAI Codex 主力 (GPT-6.1 Sol)",
    },
    "codex-astra": {
        "route": "codex",
        "model": "gpt-6-astra",
        "desc": "OpenAI Codex 深度推理 (GPT-6 Astra)",
    },
    "codex-terra": {
        "route": "codex",
        "model": "gpt-6.1-terra",
        "desc": "OpenAI Codex 平衡旗舰 (GPT-6.1 Terra)",
    },
    "gemini-junzan": {
        "route": "gemini-junzan",
        "model": "gemini-4-hydrogen-junzan",
        "desc": "Google Antigravity 账号1 · junzanli1 (Gemini 4 Hydrogen)",
    },
    "gemini-junzan-argon": {
        "route": "gemini-junzan",
        "model": "orchestrator-argon-junzan",
        "desc": "Google Antigravity 账号1 · junzanli1 (Orchestrator Argon)",
    },
    "gemini-lili": {
        "route": "gemini-lili",
        "model": "gemini-4-hydrogen-lili",
        "desc": "Google Antigravity 账号2 · lilijunzan (Gemini 4 Hydrogen)",
    },
    "gemini-lili-argon": {
        "route": "gemini-lili",
        "model": "orchestrator-argon-lili",
        "desc": "Google Antigravity 账号2 · lilijunzan (Orchestrator Argon)",
    },
    "claude": {
        "route": "claude",
        "model": "claude-sonnet-4-6",
        "desc": "Claude 编程主力 (Claude Sonnet 4.6)",
    },
    "claude-sonnet-5.5": {
        "route": "claude",
        "model": "claude-sonnet-5-5-high",
        "desc": "Claude Sonnet 5.5 High",
    },
    "claude-opus": {
        "route": "claude",
        "model": "claude-opus-4-6-thinking",
        "desc": "Claude 深度思考 (Claude Opus 4.6 Thinking)",
    },
    "workbuddy": {
        "route": "workbuddy",
        "model": "deepseek-v4.1-flash",
        "desc": "WorkBuddy 国内版 账号1 · Junzan (DeepSeek V4.1 Flash)",
    },
    "workbuddy-hy4": {
        "route": "workbuddy",
        "model": "hy4",
        "desc": "WorkBuddy 国内版 账号1 · Junzan (混元 Hy4)",
    },
    "workbuddy2": {
        "route": "workbuddy2",
        "model": "deepseek-v4.1-flash-wb2",
        "desc": "WorkBuddy 国内版 账号2 · 天材 (DeepSeek V4.1 Flash)",
    },
    "workbuddy2-hy4": {
        "route": "workbuddy2",
        "model": "hy4-wb2",
        "desc": "WorkBuddy 国内版 账号2 · 天材 (混元 Hy4)",
    },
    "workbuddy-ai": {
        "route": "workbuddy-ai",
        "model": "gpt-6.1-sol",
        "desc": "WorkBuddy AI 海外国际版 Pro (GPT-6.1 Sol)",
    },
    "grok": {
        "route": "workbuddy-ai",
        "model": "wb-ai-grok-4.7",
        "desc": "WorkBuddy AI 海外国际版 Pro (Grok 4.7)",
    },
}

TOOLS_SCHEMA = [
    {
        "name": "list_available_workers",
        "description": "列出本地 127.0.0.1:8300 可用于并行调度的所有 AI Worker 预设（涵盖 Codex、Google 双账号、Claude、WorkBuddy 双账号、WorkBuddy AI Pro）。",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "parallel_dispatch",
        "description": "将多个相互独立的子任务同时并发分发给不同的本地 AI 模型并行执行并汇总结果。适合拆解复杂需求、多模块并行编写、多文档并行分析。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tasks": {
                    "type": "array",
                    "description": "子任务列表",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "子任务名称"},
                            "worker": {
                                "type": "string",
                                "description": "预设 worker 名，如 codex, gemini-junzan, gemini-lili, claude, claude-opus, workbuddy, workbuddy2, workbuddy-ai, grok",
                            },
                            "prompt": {"type": "string", "description": "分配给该模型的具体任务指令"},
                            "route": {"type": "string", "description": "可选：覆盖路由前缀"},
                            "model": {"type": "string", "description": "可选：覆盖模型 ID"},
                        },
                        "required": ["prompt"],
                    },
                },
                "system_prompt": {"type": "string", "description": "可选：所有子任务共享的系统提示词"},
                "timeout_seconds": {"type": "integer", "description": "单路请求超时秒数，默认 120"},
            },
            "required": ["tasks"],
        },
    },
    {
        "name": "parallel_council",
        "description": "将同一个问题、代码评审或架构方案同时发送给多个不同模型并行会诊，并自动由主模型提炼共识与分歧。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "需要多模型并行讨论/评审的问题"},
                "workers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "可选：参与会诊的 worker 列表，默认 ['codex', 'gemini-junzan', 'claude', 'workbuddy']",
                },
                "context": {"type": "string", "description": "可选：附带的代码片段或背景上下文"},
                "synthesize": {"type": "boolean", "description": "是否自动综合最终结论，默认 true"},
                "timeout_seconds": {"type": "integer", "description": "单路请求超时秒数，默认 120"},
            },
            "required": ["question"],
        },
    },
]


async def _call_stream_chat(
    session: aiohttp.ClientSession,
    route: str,
    model: str,
    prompt: str,
    system_prompt: str = "",
    timeout_seconds: int = 120,
) -> Dict[str, Any]:
    t0 = time.time()
    url = f"{ROUTER_BASE}/{route}/v1/chat/completions"
    messages: List[Dict[str, str]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "max_tokens": 8192,
    }
    headers = {
        "Authorization": "Bearer sk-unified-proxy",
        "Content-Type": "application/json",
    }

    chunks: List[str] = []
    try:
        timeout = aiohttp.ClientTimeout(total=timeout_seconds)
        async with session.post(url, json=payload, headers=headers, timeout=timeout) as resp:
            if resp.status != 200:
                err_text = await resp.text()
                return {
                    "ok": False,
                    "status": resp.status,
                    "route": route,
                    "model": model,
                    "elapsed_s": round(time.time() - t0, 2),
                    "error": err_text[:400],
                }

            buffer = b""
            done = False
            async for raw in resp.content.iter_any():
                buffer += raw
                while b"\n" in buffer:
                    line_bytes, buffer = buffer.split(b"\n", 1)
                    line = line_bytes.decode("utf-8", errors="replace").strip()
                    if not line or line.startswith(":") or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        done = True
                        break
                    try:
                        obj = json.loads(data_str)
                        if isinstance(obj, dict) and obj.get("error"):
                            err_obj = obj["error"]
                            err_msg = err_obj.get("message") if isinstance(err_obj, dict) else str(err_obj)
                            return {
                                "ok": False,
                                "status": 502,
                                "route": route,
                                "model": model,
                                "elapsed_s": round(time.time() - t0, 2),
                                "error": err_msg[:400],
                            }
                        choices = obj.get("choices") or []
                        if choices:
                            delta = choices[0].get("delta") or {}
                            content = delta.get("content")
                            if content:
                                chunks.append(content)
                    except Exception:
                        continue
                if done:
                    break

        return {
            "ok": True,
            "status": 200,
            "route": route,
            "model": model,
            "elapsed_s": round(time.time() - t0, 2),
            "content": "".join(chunks),
        }
    except Exception as exc:
        return {
            "ok": False,
            "status": 0,
            "route": route,
            "model": model,
            "elapsed_s": round(time.time() - t0, 2),
            "error": f"{type(exc).__name__}: {exc}",
        }


def _resolve_worker(task: Dict[str, Any]) -> tuple[str, str]:
    worker = task.get("worker", "codex")
    preset = WORKER_PRESETS.get(worker, WORKER_PRESETS["codex"])
    route = task.get("route") or preset["route"]
    model = task.get("model") or preset["model"]
    return route, model


def list_available_workers() -> str:
    lines = ["可用并行 AI Worker 列表（本地 127.0.0.1:8300 零跳点直连）："]
    for name, info in WORKER_PRESETS.items():
        lines.append(f"- `{name}` -> `{info['route']}/{info['model']}` | {info['desc']}")
    return "\n".join(lines)


async def parallel_dispatch(
    tasks: List[Dict[str, Any]],
    system_prompt: str = "",
    timeout_seconds: int = 120,
) -> str:
    if not tasks:
        return "错误：tasks 列表不能为空。"

    t_start = time.time()
    async with aiohttp.ClientSession() as session:
        coros = []
        meta = []
        for idx, task in enumerate(tasks):
            route, model = _resolve_worker(task)
            name = task.get("name") or f"task-{idx + 1}"
            prompt = task.get("prompt", "")
            meta.append((name, task.get("worker", route), route, model))
            coros.append(
                _call_stream_chat(
                    session=session,
                    route=route,
                    model=model,
                    prompt=prompt,
                    system_prompt=system_prompt,
                    timeout_seconds=timeout_seconds,
                )
            )
        results = await asyncio.gather(*coros)

    total_elapsed = round(time.time() - t_start, 2)
    sections = [f"### 并行任务执行报告（共 {len(results)} 路并发，总耗时 {total_elapsed}s）\n"]
    for (name, worker, route, model), res in zip(meta, results):
        if res["ok"]:
            sections.append(
                f"#### ✅ {name} (`{worker}` → `{route}/{model}`, {res['elapsed_s']}s)\n"
                f"{res['content']}\n"
            )
        else:
            sections.append(
                f"#### ❌ {name} (`{worker}` → `{route}/{model}`, {res['elapsed_s']}s)\n"
                f"错误 ({res['status']}): {res['error']}\n"
            )
    return "\n---\n".join(sections)


async def parallel_council(
    question: str,
    workers: Optional[List[str]] = None,
    context: str = "",
    synthesize: bool = True,
    timeout_seconds: int = 120,
) -> str:
    chosen = workers or ["codex", "gemini-junzan", "claude", "workbuddy"]
    full_prompt = f"{context}\n\n{question}".strip() if context else question

    t_start = time.time()
    async with aiohttp.ClientSession() as session:
        coros = []
        meta = []
        for w in chosen:
            route, model = _resolve_worker({"worker": w})
            meta.append((w, route, model))
            coros.append(
                _call_stream_chat(
                    session=session,
                    route=route,
                    model=model,
                    prompt=full_prompt,
                    system_prompt="你是一位严谨的技术与学术评审专家，请给出清晰、可执行的独立分析。",
                    timeout_seconds=timeout_seconds,
                )
            )
        results = await asyncio.gather(*coros)

        synthesis_text = ""
        if synthesize:
            valid_parts = []
            for (w, route, model), res in zip(meta, results):
                if res["ok"] and res["content"].strip():
                    valid_parts.append(f"【{w} ({route}/{model})】:\n{res['content']}")
            if valid_parts:
                synth_prompt = (
                    f"原始问题：\n{question}\n\n"
                    f"以下是 {len(valid_parts)} 位不同模型专家的独立回答，请提炼共识、指出分歧并给出最终最优结论：\n\n"
                    + "\n\n---\n\n".join(valid_parts)
                )
                synth_res = await _call_stream_chat(
                    session=session,
                    route="codex",
                    model="gpt-6.1-sol",
                    prompt=synth_prompt,
                    system_prompt="你是首席架构师，负责综合多方模型意见形成最终决策。",
                    timeout_seconds=timeout_seconds,
                )
                if synth_res["ok"]:
                    synthesis_text = synth_res["content"]

    total_elapsed = round(time.time() - t_start, 2)
    out = [f"### 多模型并行会诊报告（{len(chosen)} 路并发，总耗时 {total_elapsed}s）\n"]
    if synthesis_text:
        out.append(f"#### 🏆 综合最终结论 (`codex/gpt-6.1-sol`)\n{synthesis_text}\n")
    for (w, route, model), res in zip(meta, results):
        if res["ok"]:
            out.append(f"#### 💡 {w} (`{route}/{model}`, {res['elapsed_s']}s)\n{res['content']}\n")
        else:
            out.append(f"#### ⚠️ {w} (`{route}/{model}`, {res['elapsed_s']}s)\n错误: {res['error']}\n")
    return "\n---\n".join(out)


def handle_tool_call(name: str, args: Dict[str, Any]) -> str:
    if name == "list_available_workers":
        return list_available_workers()
    if name == "parallel_dispatch":
        return asyncio.run(
            parallel_dispatch(
                tasks=args.get("tasks", []),
                system_prompt=args.get("system_prompt", ""),
                timeout_seconds=int(args.get("timeout_seconds", 120)),
            )
        )
    if name == "parallel_council":
        return asyncio.run(
            parallel_council(
                question=args.get("question", ""),
                workers=args.get("workers"),
                context=args.get("context", ""),
                synthesize=bool(args.get("synthesize", True)),
                timeout_seconds=int(args.get("timeout_seconds", 120)),
            )
        )
    raise ValueError(f"Unknown tool: {name}")


def send_response(obj: Dict[str, Any]):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main():
    while True:
        raw_line = sys.stdin.readline()
        if not raw_line:
            break
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue

        method = req.get("method", "")
        msg_id = req.get("id")

        if method == "initialize":
            send_response({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "multi-model-swarm", "version": "1.0.0"},
                },
            })
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            send_response({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"tools": TOOLS_SCHEMA},
            })
        elif method == "tools/call":
            params = req.get("params", {})
            t_name = params.get("name", "")
            t_args = params.get("arguments", {}) or {}
            try:
                res = handle_tool_call(t_name, t_args)
                send_response({
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "content": [{"type": "text", "text": res}],
                        "isError": False,
                    },
                })
            except Exception as err:
                send_response({
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Error executing {t_name}: {err}"}],
                        "isError": True,
                    },
                })
        elif msg_id is not None:
            send_response({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {},
            })


if __name__ == "__main__":
    main()
