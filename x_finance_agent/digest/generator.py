from datetime import date

from x_finance_agent.extraction.schemas import ExtractedEvent


def render_daily_digest(
    report_date: date,
    grouped_events: dict[str, list[ExtractedEvent]],
    validations: list[dict[str, str]],
) -> str:
    lines = [f"# X 金融日报 - {report_date.isoformat()}", "", "## 今日主题", ""]
    for cluster_key, events in grouped_events.items():
        lines.append(f"- `{cluster_key}`")
        for event in events:
            lines.append(
                f"  - {event.event_title} | {','.join(event.tickers)} | {event.stance} | 置信度 {event.confidence}"
            )
    lines.extend(["", "## 历史观点验证进展", ""])
    for item in validations:
        lines.append(f"- {item['title']}")
    return "\n".join(lines) + "\n"

