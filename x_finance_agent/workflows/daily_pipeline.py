from datetime import date
from pathlib import Path

from x_finance_agent.collector.types import TimelineSource
from x_finance_agent.delivery.markdown_writer import write_markdown_report
from x_finance_agent.digest.generator import render_daily_digest
from x_finance_agent.normalizer.service import normalize_post


class DailyPipeline:
    def __init__(
        self,
        collector,
        filter_agent,
        extractor,
        comment_analyzer,
        reports_dir: Path,
        ingestion_store=None,
        event_store=None,
        session=None,
        comments_limit: int = 20,
    ) -> None:  # noqa: ANN001
        self._collector = collector
        self._filter_agent = filter_agent
        self._extractor = extractor
        self._comment_analyzer = comment_analyzer
        self._reports_dir = reports_dir
        self._ingestion_store = ingestion_store
        self._event_store = event_store
        self._session = session
        self._comments_limit = comments_limit

    async def run(self, report_date: date) -> Path:
        collected = []
        for source in (
            TimelineSource.FOLLOWING,
            TimelineSource.FOR_YOU,
            TimelineSource.AUTHOR_LIST,
        ):
            collected.extend(await self._collector.collect_source(source, limit=20))

        seen_dedupe_keys: set[str] = set()
        events = []
        for post in collected:
            normalized = normalize_post(post)
            decision = await self._filter_agent.classify(normalized)
            persisted_bundle = None
            if self._ingestion_store is not None and self._session is not None:
                persisted_bundle = await self._ingestion_store.persist_post_bundle(
                    self._session,
                    post,
                    normalized,
                    decision,
                )
            if not decision.is_finance:
                continue
            dedupe_key = str(normalized["dedupe_key"])
            if dedupe_key in seen_dedupe_keys:
                continue
            seen_dedupe_keys.add(dedupe_key)
            collected_comments = await self._collect_comments_for_post(post)
            comment_texts = [comment["content_text"] for comment in collected_comments]
            comment_analysis = await self._comment_analyzer.analyze(post.content_text, comment_texts)
            event = await self._extractor.extract(
                normalized,
                decision,
                collected_comments
                or [{"comment_id": "synthetic", "content_text": point} for point in comment_analysis.top_supporting_points],
            )
            events.append(event)
            if (
                self._event_store is not None
                and self._session is not None
                and persisted_bundle is not None
            ):
                await self._event_store.persist_event(
                    self._session,
                    persisted_bundle.raw_post_id,
                    event,
                    post.captured_at,
                )

        grouped_events = {"daily:primary": events}
        markdown = render_daily_digest(report_date, grouped_events, [])
        if self._event_store is not None and self._session is not None:
            await self._event_store.persist_digest(
                self._session,
                report_date=report_date,
                title=f"X 金融日报 - {report_date.isoformat()}",
                content_markdown=markdown,
                meta_json={"event_count": len(events)},
            )
        return write_markdown_report(report_date, markdown, self._reports_dir)

    async def _collect_comments_for_post(self, post) -> list[dict[str, object]]:  # noqa: ANN001
        collect_comments = getattr(self._collector, "collect_comments", None)
        status_url = getattr(post, "status_url", None)
        if not callable(collect_comments) or not status_url:
            return []
        comments = await collect_comments(status_url, limit=self._comments_limit)
        return [comment.model_dump() for comment in comments]
