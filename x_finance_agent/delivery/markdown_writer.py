from datetime import date
from pathlib import Path


def write_markdown_report(report_date: date, markdown: str, base_dir: Path) -> Path:
    target_dir = base_dir / "daily"
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / f"{report_date.isoformat()}-x-finance-digest.md"
    target_path.write_text(markdown, encoding="utf-8")
    return target_path

