from datetime import date
from pathlib import Path

from x_finance_agent.collector.types import TimelineSource
from x_finance_agent.delivery.markdown_writer import write_markdown_report
from x_finance_agent.digest.generator import render_daily_digest
from x_finance_agent.normalizer.service import normalize_post


class DailyPipeline:
    def __init__(self, collector, filter_agent, extractor, comment_analyzer, reports_dir: Path) -> None:  # noqa: ANN001
        self._collector = collector
        self._filter_agent = filter_agent
        self._extractor = extractor
        self._comment_analyzer = comment_analyzer
        self._reports_dir = reports_dir

    async def run(self, report_date: date) -> Path:
        collected = []
        for source in (
            TimelineSource.FOLLOWING,
            TimelineSource.FOR_YOU,
            TimelineSource.AUTHOR_LIST,
        ):
            collected.extend(await self._collector.collect_source(source, limit=20))

        events = []
        for post in collected:
            normalized = normalize_post(post)
            decision = await self._filter_agent.classify(normalized)
            if not decision.is_finance:
                continue
            comment_analysis = await self._comment_analyzer.analyze(post.content_text, [])
            event = await self._extractor.extract(
                normalized,
                decision,
                [{"comment_id": "synthetic", "content_text": point} for point in comment_analysis.top_supporting_points],
            )
            events.append(event)

        grouped_events = {"daily:primary": events}
        markdown = render_daily_digest(report_date, grouped_events, [])
        return write_markdown_report(report_date, markdown, self._reports_dir)

