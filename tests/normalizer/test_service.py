from datetime import UTC, datetime

from x_finance_agent.collector.types import CollectedPost, TimelineSource
from x_finance_agent.normalizer.service import normalize_post


def test_normalize_post_extracts_ticker_and_dedupe_key() -> None:
    normalized = normalize_post(
        CollectedPost(
            source_tab=TimelineSource.FOLLOWING,
            post_id="19001",
            author_handle="macro_view",
            author_name="Macro View",
            content_text="NVDA demand is still strong.   $NVDA   #AI",
            posted_at=datetime(2026, 6, 23, 7, 30, tzinfo=UTC),
            captured_at=datetime(2026, 6, 23, 8, 0, tzinfo=UTC),
            metrics={"like_count": 12},
            urls=[],
            media=[],
        )
    )

    assert normalized["tickers_hint"] == ["NVDA"]
    assert normalized["hashtags"] == ["AI"]
    assert len(str(normalized["dedupe_key"])) == 64

