from pathlib import Path
from types import SimpleNamespace

import pytest

from x_finance_agent.runtime import run_cdp_smoke_test


class FakePage:
    def __init__(self, url: str) -> None:
        self.url = url


class FakeContext:
    def __init__(self, pages) -> None:  # noqa: ANN001
        self.pages = pages


class FakeCDPSession:
    def __init__(self, context) -> None:  # noqa: ANN001
        self.context = context
        self.closed = False

    async def close(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_run_cdp_smoke_test_reports_x_pages_and_closes_session(tmp_path: Path) -> None:
    settings = SimpleNamespace(
        x_cdp_endpoint="http://127.0.0.1:9222",
        reports_dir=tmp_path,
    )
    fake_session = FakeCDPSession(
        FakeContext(
            [
                FakePage("https://x.com/home"),
                FakePage("https://x.com/lookvincent/status/123"),
                FakePage("https://example.com"),
            ]
        )
    )
    connector_calls: list[str] = []

    async def fake_connector(endpoint_url: str):  # noqa: ANN001
        connector_calls.append(endpoint_url)
        return fake_session

    result = await run_cdp_smoke_test(settings, connector=fake_connector)

    assert connector_calls == ["http://127.0.0.1:9222"]
    assert result.endpoint == "http://127.0.0.1:9222"
    assert result.page_count == 3
    assert result.has_x_page is True
    assert result.x_page_urls == [
        "https://x.com/home",
        "https://x.com/lookvincent/status/123",
    ]
    assert fake_session.closed is True
