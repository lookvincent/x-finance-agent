from datetime import date, datetime
from pathlib import Path

import pytest
from sqlalchemy import func, select

from x_finance_agent.collector.types import CollectedPost, TimelineSource
from x_finance_agent.collector.types import CollectedComment
from x_finance_agent.models.digest import Digest
from x_finance_agent.models.event import Event
from x_finance_agent.models.filter_result import FilterResult
from x_finance_agent.models.normalized_post import NormalizedPost
from x_finance_agent.models.raw_post import RawPost
from x_finance_agent.persistence.event_store import EventStore
from x_finance_agent.persistence.ingestion_store import IngestionStore
from x_finance_agent.workflows.daily_pipeline import DailyPipeline


class FakeCollector:
    async def collect_source(self, source: TimelineSource, limit: int = 20):  # noqa: ANN001
        return [
            CollectedPost(
                source_tab=source,
                post_id="19001",
                author_handle="macro_view",
                author_name="Macro View",
                content_text="Fed cut odds rise. $QQQ",
                posted_at=datetime(2026, 6, 23, 7, 30),
                captured_at=datetime(2026, 6, 23, 8, 0),
                metrics={"like_count": 20},
                urls=[],
                media=[],
            )
        ]


class FakeFilterAgent:
    async def classify(self, normalized_post):  # noqa: ANN001
        from x_finance_agent.filtering.schemas import FilterDecision

        return FilterDecision(
            is_finance=True,
            asset_classes=["US_STOCK"],
            tickers=["QQQ"],
            finance_score=88,
            signal_score=80,
            noise_score=10,
            reason_tags=["macro"],
        )


class FakeExtractor:
    async def extract(self, normalized_post, decision, comments):  # noqa: ANN001
        from x_finance_agent.extraction.schemas import ExtractedEvent

        return ExtractedEvent(
            event_title="Fed cut odds rise",
            event_type="macro",
            tickers=["QQQ"],
            stance="bullish",
            thesis="Cuts support growth assets",
            logic_chain=["inflation cools"],
            confidence=0.8,
        )


class FakeCommentAnalyzer:
    async def analyze(self, post_text, comments):  # noqa: ANN001
        from x_finance_agent.extraction.schemas import CommentAnalysis

        return CommentAnalysis(consensus="none")


@pytest.mark.asyncio
async def test_daily_pipeline_writes_digest_file(tmp_path: Path) -> None:
    pipeline = DailyPipeline(
        collector=FakeCollector(),
        filter_agent=FakeFilterAgent(),
        extractor=FakeExtractor(),
        comment_analyzer=FakeCommentAnalyzer(),
        reports_dir=tmp_path,
    )

    report_path = await pipeline.run(report_date=date(2026, 6, 23))

    assert report_path.name == "2026-06-23-x-finance-digest.md"
    assert report_path.read_text(encoding="utf-8").startswith("# X 金融日报")


@pytest.mark.asyncio
async def test_daily_pipeline_persists_deduped_posts_and_filter_results(
    tmp_path: Path,
    db_session,
) -> None:
    pipeline = DailyPipeline(
        collector=FakeCollector(),
        filter_agent=FakeFilterAgent(),
        extractor=FakeExtractor(),
        comment_analyzer=FakeCommentAnalyzer(),
        reports_dir=tmp_path,
        ingestion_store=IngestionStore(),
        event_store=EventStore(),
        session=db_session,
    )

    await pipeline.run(report_date=date(2026, 6, 23))
    await db_session.commit()

    raw_posts = await db_session.scalar(select(func.count()).select_from(RawPost))
    normalized_posts = await db_session.scalar(select(func.count()).select_from(NormalizedPost))
    filter_results = await db_session.scalar(select(func.count()).select_from(FilterResult))

    assert raw_posts == 1
    assert normalized_posts == 1
    assert filter_results == 1


@pytest.mark.asyncio
async def test_daily_pipeline_persists_single_event_and_digest_record_for_duplicate_inputs(
    tmp_path: Path,
    db_session,
) -> None:
    pipeline = DailyPipeline(
        collector=FakeCollector(),
        filter_agent=FakeFilterAgent(),
        extractor=FakeExtractor(),
        comment_analyzer=FakeCommentAnalyzer(),
        reports_dir=tmp_path,
        ingestion_store=IngestionStore(),
        event_store=EventStore(),
        session=db_session,
    )

    await pipeline.run(report_date=date(2026, 6, 23))
    await db_session.commit()

    event_count = await db_session.scalar(select(func.count()).select_from(Event))
    digest_count = await db_session.scalar(select(func.count()).select_from(Digest))
    digest = await db_session.scalar(select(Digest))

    assert event_count == 1
    assert digest_count == 1
    assert digest is not None
    assert digest.digest_date == "2026-06-23"
    assert "Fed cut odds rise" in digest.content_markdown


class CommentAwareCollector(FakeCollector):
    def __init__(self) -> None:
        self.comment_calls: list[tuple[str, int]] = []

    async def collect_source(self, source: TimelineSource, limit: int = 20):  # noqa: ANN001
        return [
            CollectedPost(
                source_tab=source,
                post_id="19001",
                status_url="https://x.com/macro_view/status/19001",
                author_handle="macro_view",
                author_name="Macro View",
                content_text="Fed cut odds rise. $QQQ",
                posted_at=datetime(2026, 6, 23, 7, 30),
                captured_at=datetime(2026, 6, 23, 8, 0),
                metrics={"like_count": 20},
                urls=[],
                media=[],
            )
        ]

    async def collect_comments(self, status_url: str, limit: int = 20):  # noqa: ANN001
        self.comment_calls.append((status_url, limit))
        return [
            CollectedComment(
                comment_id="29001",
                status_url="https://x.com/commenter/status/29001",
                author_handle="commenter",
                author_name="Commenter",
                content_text="This lines up with recent CPI prints",
                posted_at=datetime(2026, 6, 23, 7, 45),
                captured_at=datetime(2026, 6, 23, 8, 0),
                metrics={"like_count": 2},
            )
        ]


class SpyCommentAnalyzer:
    def __init__(self) -> None:
        self.received_comments: list[str] | None = None

    async def analyze(self, post_text, comments):  # noqa: ANN001
        from x_finance_agent.extraction.schemas import CommentAnalysis

        self.received_comments = comments
        return CommentAnalysis(consensus="mixed", top_supporting_points=comments)


class SpyExtractor:
    def __init__(self) -> None:
        self.received_comments: list[dict[str, object]] | None = None

    async def extract(self, normalized_post, decision, comments):  # noqa: ANN001
        from x_finance_agent.extraction.schemas import ExtractedEvent

        self.received_comments = comments
        return ExtractedEvent(
            event_title="Fed cut odds rise",
            event_type="macro",
            tickers=["QQQ"],
            stance="bullish",
            thesis="Cuts support growth assets",
            logic_chain=["inflation cools"],
            confidence=0.8,
        )


@pytest.mark.asyncio
async def test_daily_pipeline_uses_collector_comments_when_available(tmp_path: Path) -> None:
    collector = CommentAwareCollector()
    comment_analyzer = SpyCommentAnalyzer()
    extractor = SpyExtractor()
    pipeline = DailyPipeline(
        collector=collector,
        filter_agent=FakeFilterAgent(),
        extractor=extractor,
        comment_analyzer=comment_analyzer,
        reports_dir=tmp_path,
    )

    await pipeline.run(report_date=date(2026, 6, 23))

    assert collector.comment_calls == [("https://x.com/macro_view/status/19001", 20)]
    assert comment_analyzer.received_comments == ["This lines up with recent CPI prints"]
    assert extractor.received_comments == [
        {
            "platform": "x",
            "comment_id": "29001",
            "status_url": "https://x.com/commenter/status/29001",
            "author_handle": "commenter",
            "author_name": "Commenter",
            "content_text": "This lines up with recent CPI prints",
            "posted_at": datetime(2026, 6, 23, 7, 45),
            "captured_at": datetime(2026, 6, 23, 8, 0),
            "metrics": {"like_count": 2},
        }
    ]
