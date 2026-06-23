from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from x_finance_agent.extraction.schemas import ExtractedEvent
from x_finance_agent.models.digest import Digest
from x_finance_agent.models.event import Event


class EventStore:
    async def persist_event(
        self,
        session: AsyncSession,
        raw_post_id: int,
        event: ExtractedEvent,
        seen_at: datetime | None,
    ) -> Event:
        statement = select(Event).where(
            Event.primary_post_id == raw_post_id,
            Event.event_title == event.event_title,
        )
        existing = await session.scalar(statement)
        if existing is not None:
            existing.event_type = event.event_type
            existing.stance = event.stance
            existing.thesis = event.thesis
            existing.logic_chain_json = event.logic_chain
            existing.tickers_json = event.tickers
            existing.confidence = event.confidence
            existing.last_updated_at = seen_at or existing.last_updated_at
            await session.flush()
            return existing

        record = Event(
            primary_post_id=raw_post_id,
            event_title=event.event_title,
            event_type=event.event_type,
            stance=event.stance,
            thesis=event.thesis,
            logic_chain_json=event.logic_chain,
            tickers_json=event.tickers,
            confidence=event.confidence,
            status="pending",
            first_seen_at=seen_at or datetime.utcnow(),
            last_updated_at=seen_at or datetime.utcnow(),
        )
        session.add(record)
        await session.flush()
        return record

    async def persist_digest(
        self,
        session: AsyncSession,
        report_date: date,
        title: str,
        content_markdown: str,
        digest_type: str = "daily",
        meta_json: dict | None = None,
    ) -> Digest:
        statement = select(Digest).where(
            Digest.digest_type == digest_type,
            Digest.digest_date == report_date.isoformat(),
        )
        existing = await session.scalar(statement)
        if existing is not None:
            existing.title = title
            existing.content_markdown = content_markdown
            existing.meta_json = meta_json or {}
            await session.flush()
            return existing

        digest = Digest(
            digest_type=digest_type,
            digest_date=report_date.isoformat(),
            title=title,
            content_markdown=content_markdown,
            meta_json=meta_json or {},
        )
        session.add(digest)
        await session.flush()
        return digest

