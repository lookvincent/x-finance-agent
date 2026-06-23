from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from x_finance_agent.runtime import run_collect_once


class FakeCDPSession:
    def __init__(self) -> None:
        self.context = object()
        self.closed = False

    async def close(self) -> None:
        self.closed = True


class FakeEngine:
    def __init__(self) -> None:
        self.disposed = False

    async def dispose(self) -> None:
        self.disposed = True


class FakeSession:
    def __init__(self) -> None:
        self.committed = False

    async def commit(self) -> None:
        self.committed = True


class FakeSessionContext:
    def __init__(self, session: FakeSession) -> None:
        self.session = session

    async def __aenter__(self) -> FakeSession:
        return self.session

    async def __aexit__(self, exc_type, exc, tb) -> None:  # noqa: ANN001
        return None


class FakePipeline:
    def __init__(self, result_path: Path) -> None:
        self.result_path = result_path
        self.report_dates: list[date] = []

    async def run(self, report_date: date) -> Path:
        self.report_dates.append(report_date)
        return self.result_path


@pytest.mark.asyncio
async def test_run_collect_once_connects_over_cdp_runs_pipeline_and_cleans_up(tmp_path: Path) -> None:
    settings = SimpleNamespace(
        x_cdp_endpoint="http://127.0.0.1:9222",
        openai_api_key="test-key",
        openai_model="gpt-4.1-mini",
        database_url="sqlite+aiosqlite:///:memory:",
        reports_dir=tmp_path,
    )
    fake_cdp_session = FakeCDPSession()
    fake_engine = FakeEngine()
    fake_db_session = FakeSession()
    fake_pipeline = FakePipeline(tmp_path / "daily" / "2026-06-23-x-finance-digest.md")
    connector_calls: list[str] = []
    pipeline_factory_calls: list[dict[str, object]] = []

    async def fake_connector(endpoint_url: str):  # noqa: ANN001
        connector_calls.append(endpoint_url)
        return fake_cdp_session

    def fake_engine_factory(database_url: str):  # noqa: ANN001
        assert database_url == "sqlite+aiosqlite:///:memory:"
        return fake_engine, lambda: FakeSessionContext(fake_db_session)

    def fake_pipeline_factory(**kwargs):  # noqa: ANN003
        pipeline_factory_calls.append(kwargs)
        return fake_pipeline

    result_path = await run_collect_once(
        settings,
        connector=fake_connector,
        engine_factory=fake_engine_factory,
        llm_client_factory=lambda api_key, model: object(),
        collector_factory=lambda context: "collector",
        filter_agent_factory=lambda llm_client: "filter",
        extractor_factory=lambda llm_client: "extractor",
        comment_analyzer_factory=lambda llm_client: "comment_analyzer",
        ingestion_store_factory=lambda: "ingestion_store",
        event_store_factory=lambda: "event_store",
        pipeline_factory=fake_pipeline_factory,
        report_date=date(2026, 6, 23),
    )

    assert result_path == tmp_path / "daily" / "2026-06-23-x-finance-digest.md"
    assert connector_calls == ["http://127.0.0.1:9222"]
    assert pipeline_factory_calls[0]["collector"] == "collector"
    assert pipeline_factory_calls[0]["reports_dir"] == tmp_path
    assert fake_pipeline.report_dates == [date(2026, 6, 23)]
    assert fake_db_session.committed is True
    assert fake_cdp_session.closed is True
    assert fake_engine.disposed is True

