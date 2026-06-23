import pytest

from x_finance_agent.collector.cdp import connect_over_cdp


class FakeBrowser:
    def __init__(self, context) -> None:  # noqa: ANN001
        self.contexts = [context]
        self.closed = False

    async def close(self) -> None:
        self.closed = True


class FakeChromium:
    def __init__(self, browser: FakeBrowser) -> None:
        self.browser = browser
        self.calls: list[tuple[str, int, bool]] = []

    async def connect_over_cdp(self, endpoint_url: str, timeout: int, no_defaults: bool):  # noqa: ANN001
        self.calls.append((endpoint_url, timeout, no_defaults))
        return self.browser


class FakePlaywright:
    def __init__(self, chromium: FakeChromium) -> None:
        self.chromium = chromium
        self.stopped = False

    async def stop(self) -> None:
        self.stopped = True


class FakePlaywrightFactory:
    def __init__(self, playwright: FakePlaywright) -> None:
        self.playwright = playwright

    def __call__(self):  # noqa: D401
        return self

    async def start(self) -> FakePlaywright:
        return self.playwright


@pytest.mark.asyncio
async def test_connect_over_cdp_returns_default_context_and_closes_resources() -> None:
    context = object()
    browser = FakeBrowser(context)
    chromium = FakeChromium(browser)
    playwright = FakePlaywright(chromium)

    session = await connect_over_cdp(
        "http://127.0.0.1:9222",
        playwright_factory=FakePlaywrightFactory(playwright),
        timeout_ms=45000,
    )

    assert session.context is context
    assert chromium.calls == [("http://127.0.0.1:9222", 45000, True)]

    await session.close()

    assert browser.closed is True
    assert playwright.stopped is True

