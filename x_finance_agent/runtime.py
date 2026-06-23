from datetime import date
from pathlib import Path

from x_finance_agent.collector.cdp import connect_over_cdp
from x_finance_agent.collector.service import XCollector
from x_finance_agent.comments.analyzer import CommentAnalyzer
from x_finance_agent.config import Settings, get_settings
from x_finance_agent.db import create_engine_and_session
from x_finance_agent.extraction.agent import EventExtractor
from x_finance_agent.filtering.agent import FilterAgent
from x_finance_agent.llm.client import JSONLLMClient
from x_finance_agent.persistence.event_store import EventStore
from x_finance_agent.persistence.ingestion_store import IngestionStore
from x_finance_agent.workflows.daily_pipeline import DailyPipeline


async def run_collect_once(
    settings: Settings,
    *,
    connector=connect_over_cdp,
    engine_factory=create_engine_and_session,
    llm_client_factory=JSONLLMClient,
    collector_factory=XCollector,
    filter_agent_factory=FilterAgent,
    extractor_factory=EventExtractor,
    comment_analyzer_factory=CommentAnalyzer,
    ingestion_store_factory=IngestionStore,
    event_store_factory=EventStore,
    pipeline_factory=DailyPipeline,
    report_date: date | None = None,
) -> Path:
    cdp_session = await connector(settings.x_cdp_endpoint)
    engine, session_factory = engine_factory(settings.database_url)
    llm_client = llm_client_factory(settings.openai_api_key, settings.openai_model)

    try:
        async with session_factory() as session:
            pipeline = pipeline_factory(
                collector=collector_factory(cdp_session.context),
                filter_agent=filter_agent_factory(llm_client),
                extractor=extractor_factory(llm_client),
                comment_analyzer=comment_analyzer_factory(llm_client),
                reports_dir=settings.reports_dir,
                ingestion_store=ingestion_store_factory(),
                event_store=event_store_factory(),
                session=session,
                comments_limit=getattr(settings, "x_comments_limit", 20),
            )
            resolved_report_date = report_date or date.today()
            result_path = await pipeline.run(report_date=resolved_report_date)
            await session.commit()
            return result_path
    finally:
        await cdp_session.close()
        await engine.dispose()


async def run_collect_once_from_env() -> Path:
    return await run_collect_once(get_settings())
