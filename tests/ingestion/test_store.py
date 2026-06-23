from datetime import UTC, datetime

import pytest
from sqlalchemy import func, select

from x_finance_agent.collector.types import CollectedPost, TimelineSource
from x_finance_agent.filtering.schemas import FilterDecision
from x_finance_agent.models.filter_result import FilterResult
from x_finance_agent.models.normalized_post import NormalizedPost
from x_finance_agent.models.raw_post import RawPost
from x_finance_agent.normalizer.service import normalize_post
from x_finance_agent.persistence.ingestion_store import IngestionStore


def build_post() -> CollectedPost:
    return CollectedPost(
        source_tab=TimelineSource.FOLLOWING,
        post_id="19001",
        author_handle="macro_view",
        author_name="Macro View",
        content_text="Fed cut odds rise and ETF flows support $QQQ #Macro",
        posted_at=datetime(2026, 6, 23, 7, 30, tzinfo=UTC),
        captured_at=datetime(2026, 6, 23, 8, 0, tzinfo=UTC),
        metrics={"like_count": 20},
        urls=["https://example.com/fed"],
        media=[],
    )


def build_decision() -> FilterDecision:
    return FilterDecision(
        is_finance=True,
        asset_classes=["US_STOCK", "ETF"],
        tickers=["QQQ"],
        finance_score=88,
        signal_score=80,
        noise_score=10,
        reason_tags=["macro", "etf_flow"],
    )


@pytest.mark.asyncio
async def test_ingestion_store_persists_raw_normalized_and_filter_rows(db_session) -> None:
    store = IngestionStore()
    post = build_post()
    normalized = normalize_post(post)
    decision = build_decision()

    persisted = await store.persist_post_bundle(db_session, post, normalized, decision)
    await db_session.commit()

    raw_posts = await db_session.scalar(select(func.count()).select_from(RawPost))
    normalized_posts = await db_session.scalar(select(func.count()).select_from(NormalizedPost))
    filter_results = await db_session.scalar(select(func.count()).select_from(FilterResult))

    assert persisted.raw_post_id > 0
    assert persisted.normalized_post_id > 0
    assert persisted.filter_result_id > 0
    assert raw_posts == 1
    assert normalized_posts == 1
    assert filter_results == 1


@pytest.mark.asyncio
async def test_ingestion_store_reuses_existing_post_bundle_for_duplicate_posts(db_session) -> None:
    store = IngestionStore()
    post = build_post()
    normalized = normalize_post(post)
    decision = build_decision()

    first = await store.persist_post_bundle(db_session, post, normalized, decision)
    second = await store.persist_post_bundle(db_session, post, normalized, decision)
    await db_session.commit()

    raw_posts = await db_session.scalar(select(func.count()).select_from(RawPost))
    normalized_posts = await db_session.scalar(select(func.count()).select_from(NormalizedPost))
    filter_results = await db_session.scalar(select(func.count()).select_from(FilterResult))

    assert first.raw_post_id == second.raw_post_id
    assert first.normalized_post_id == second.normalized_post_id
    assert raw_posts == 1
    assert normalized_posts == 1
    assert filter_results == 1

