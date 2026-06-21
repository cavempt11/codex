"""Utilities for persisting generated Markdown reports."""

from __future__ import annotations

from datetime import date
from pathlib import Path


def save_markdown_report(report: str, report_dir: str = "reports") -> Path:
    """Save the final report to reports/temu_jp_report_YYYY-MM-DD.md."""

    output_dir = Path(report_dir)
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / f"temu_jp_report_{date.today().isoformat()}.md"
    output_path.write_text(report, encoding="utf-8")
    return output_path
