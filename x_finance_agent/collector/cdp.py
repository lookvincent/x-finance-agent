from dataclasses import dataclass

from playwright.async_api import Browser, BrowserContext, async_playwright


@dataclass(slots=True)
class CDPSession:
    playwright: object
    browser: Browser
    context: BrowserContext

    async def close(self) -> None:
        await self.browser.close()
        await self.playwright.stop()  # type: ignore[attr-defined]


async def connect_over_cdp(
    endpoint_url: str,
    *,
    playwright_factory=async_playwright,
    timeout_ms: int = 30000,
) -> CDPSession:
    playwright_manager = playwright_factory()
    playwright = await playwright_manager.start()
    browser = await playwright.chromium.connect_over_cdp(
        endpoint_url,
        timeout=timeout_ms,
        no_defaults=True,
    )
    if not browser.contexts:
        raise RuntimeError("No browser contexts are available via CDP.")
    return CDPSession(playwright=playwright, browser=browser, context=browser.contexts[0])

