"""Lightweight MCP server for reading Word, PowerPoint, and Excel files."""

from pathlib import Path
from typing import Any

from markitdown import MarkItDown
from mcp.server.mcpserver import MCPServer
import docx
import openpyxl

mcp = MCPServer("office-reader")
_md = MarkItDown()


def _fallback_read_docx(path: Path) -> str:
    """Extract paragraphs and tables from a .docx file via python-docx."""
    doc = docx.Document(str(path))
    parts: list[str] = []
    for p in doc.paragraphs:
        if p.text.strip():
            parts.append(p.text)
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n\n".join(parts)


@mcp.tool()
def read_office_file(file_path: str, offset: int = 0, max_chars: int = 60000) -> str:
    """Convert a Word (.docx), PowerPoint (.pptx), Excel (.xlsx/.xls), or other document into Markdown text.

    Args:
        file_path: Absolute path to the local document.
        offset: Character offset for reading long documents in chunks.
        max_chars: Maximum characters to return per call (default 60000).
    """
    path = Path(file_path).expanduser()
    if not path.is_file():
        return f"Error: File not found: {path}"

    try:
        result = _md.convert(str(path))
        text = result.text_content or ""
    except Exception:
        if path.suffix.lower() == ".docx":
            text = _fallback_read_docx(path)
        else:
            raise
    total = len(text)
    if total == 0:
        return f"(Empty content extracted from {path.name})"

    chunk = text[offset : offset + max_chars]
    if offset + max_chars < total:
        next_offset = offset + max_chars
        return (
            f"{chunk}\n\n"
            f"--- [Truncated: showing chars {offset}..{next_offset} of {total}. "
            f"Call again with offset={next_offset} to continue.] ---"
        )
    return chunk


@mcp.tool()
def inspect_excel_sheets(file_path: str, sheet_name: str = "", max_rows: int = 80) -> dict[str, Any]:
    """List sheet names in an Excel workbook (.xlsx) and preview rows from a sheet.

    Args:
        file_path: Absolute path to the .xlsx file.
        sheet_name: Optional sheet name to preview (defaults to the first sheet).
        max_rows: Maximum number of rows to return (default 80).
    """
    path = Path(file_path).expanduser()
    if not path.is_file():
        return {"error": f"File not found: {path}"}

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        sheets = wb.sheetnames
        target = sheet_name or (sheets[0] if sheets else "")
        if target not in sheets:
            return {"sheets": sheets, "error": f"Sheet '{target}' not found"}

        ws = wb[target]
        rows: list[list[Any]] = []
        for idx, row in enumerate(ws.iter_rows(values_only=True)):
            if idx >= max_rows:
                break
            rows.append(["" if v is None else v for v in row])

        return {
            "file": str(path),
            "sheets": sheets,
            "active_sheet": target,
            "total_rows": ws.max_row,
            "total_cols": ws.max_column,
            "preview_rows": rows,
        }
    finally:
        wb.close()


if __name__ == "__main__":
    mcp.run()
