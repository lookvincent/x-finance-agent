from datetime import date

from x_finance_agent.digest.generator import render_daily_digest
from x_finance_agent.extraction.schemas import ExtractedEvent


def test_render_daily_digest_contains_required_sections() -> None:
    markdown = render_daily_digest(
        report_date=date(2026, 6, 23),
        grouped_events={
            "macro:QQQ:fed-cut-odds-rise": [
                ExtractedEvent(
                    event_title="Fed cut odds rise",
                    event_type="macro",
                    tickers=["QQQ"],
                    stance="bullish",
                    thesis="Cuts support growth assets",
                    logic_chain=["inflation cools"],
                    confidence=0.8,
                )
            ]
        },
        validations=[{"title": "Past rate-cut thesis moved from pending to confirmed"}],
    )

    assert "# X 金融日报 - 2026-06-23" in markdown
    assert "## 今日主题" in markdown
    assert "## 历史观点验证进展" in markdown
    assert "Fed cut odds rise" in markdown

