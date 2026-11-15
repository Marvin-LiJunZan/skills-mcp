"""
Everything Search MCP Server for Junzan ResearchOS
Provides sub-millisecond file and folder search across all research projects and drives.
"""
import os
import sys
import json

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HUB_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "hub"))
if HUB_DIR not in sys.path:
    sys.path.insert(0, HUB_DIR)

from everything_engine import EverythingSearchEngine

_engine = EverythingSearchEngine()


def search_workspace_and_drives(query: str, kind: str = "all", scope: str = "workspace", limit: int = 30) -> dict:
    """
    Search files and folders across C:\\JunzanLi_project and local drives via Everything IPC + Turbo Index.
    - kind: 'all' | 'folder' | 'pdf' | 'doc' | 'data' | 'sim' | 'fig' | 'code'
    - scope: 'workspace' | 'all' | project_id (e.g. 'constitutive_relation', 'shennan_tunnel')
    """
    if not _engine.entries:
        if not _engine.load_cache_sync():
            _engine.rebuild_index()
    return _engine.search(query=query, kind=kind, scope=scope, limit=limit)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Everything Turbo Search CLI / MCP")
    parser.add_argument("query", nargs="?", default="", help="Search query keywords")
    parser.add_argument("--kind", default="all", help="all|folder|pdf|doc|data|sim|fig|code")
    parser.add_argument("--scope", default="workspace", help="workspace|all|<project_id>")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--rebuild", action="store_true", help="Force rebuild index cache")
    args = parser.parse_args()

    if args.rebuild or not _engine.load_cache_sync():
        _engine.rebuild_index()
    res = search_workspace_and_drives(args.query, args.kind, args.scope, args.limit)
    print(json.dumps(res, ensure_ascii=False, indent=2))
