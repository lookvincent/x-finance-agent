from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from x_finance_agent.collector.types import CollectedPost
from x_finance_agent.filtering.schemas import FilterDecision
from x_finance_agent.models.filter_result import FilterResult
from x_finance_agent.models.normalized_post import NormalizedPost
from x_finance_agent.models.raw_post import RawPost


@dataclass(slots=True)
class PersistedPostBundle:
    raw_post_id: int
    normalized_post_id: int
    filter_result_id: int


class IngestionStore:
    async def persist_post_bundle(
        self,
        session: AsyncSession,
        post: CollectedPost,
        normalized_post: dict[str, object],
        decision: FilterDecision,
    ) -> PersistedPostBundle:
        raw_post = await self._get_or_create_raw_post(session, post)
        normalized = await self._get_or_create_normalized_post(session, raw_post.id, normalized_post)
        filter_result = await self._get_or_create_filter_result(session, normalized.id, decision)
        return PersistedPostBundle(
            raw_post_id=raw_post.id,
            normalized_post_id=normalized.id,
            filter_result_id=filter_result.id,
        )

    async def _get_or_create_raw_post(self, session: AsyncSession, post: CollectedPost) -> RawPost:
        statement = select(RawPost).where(
            RawPost.platform == post.platform,
            RawPost.post_id == post.post_id,
        )
        existing = await session.scalar(statement)
        if existing is not None:
            return existing

        raw_post = RawPost(
            platform=post.platform,
            source_tab=post.source_tab.value,
            post_id=post.post_id,
            author_handle=post.author_handle,
            author_name=post.author_name,
            content_text=post.content_text,
            posted_at=post.posted_at,
            captured_at=post.captured_at,
            metrics_json=post.metrics,
            urls_json=post.urls,
            media_json=post.media,
            snapshot_status="complete",
        )
        session.add(raw_post)
        await session.flush()
        return raw_post

    async def _get_or_create_normalized_post(
        self,
        session: AsyncSession,
        raw_post_id: int,
        normalized_post: dict[str, object],
    ) -> NormalizedPost:
        statement = select(NormalizedPost).where(
            NormalizedPost.dedupe_key == str(normalized_post["dedupe_key"])
        )
        existing = await session.scalar(statement)
        if existing is not None:
            return existing

        normalized = NormalizedPost(
            raw_post_id=raw_post_id,
            normalized_text=str(normalized_post["normalized_text"]),
            language=str(normalized_post["language"]),
            tickers_hint=list(normalized_post.get("tickers_hint", [])),
            hashtags=list(normalized_post.get("hashtags", [])),
            dedupe_key=str(normalized_post["dedupe_key"]),
        )
        session.add(normalized)
        await session.flush()
        return normalized

    async def _get_or_create_filter_result(
        self,
        session: AsyncSession,
        normalized_post_id: int,
        decision: FilterDecision,
    ) -> FilterResult:
        statement = select(FilterResult).where(FilterResult.normalized_post_id == normalized_post_id)
        existing = await session.scalar(statement)
        if existing is not None:
            existing.is_finance = decision.is_finance
            existing.finance_score = decision.finance_score
            existing.signal_score = decision.signal_score
            existing.noise_score = decision.noise_score
            existing.tickers_json = decision.tickers
            existing.reason_tags = decision.reason_tags
            await session.flush()
            return existing

        filter_result = FilterResult(
            normalized_post_id=normalized_post_id,
            is_finance=decision.is_finance,
            finance_score=decision.finance_score,
            signal_score=decision.signal_score,
            noise_score=decision.noise_score,
            tickers_json=decision.tickers,
            reason_tags=decision.reason_tags,
            model_version="rule+llm:v1",
        )
        session.add(filter_result)
        await session.flush()
        return filter_result

