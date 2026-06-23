from datetime import UTC, datetime

from playwright.async_api import BrowserContext, Page

from x_finance_agent.collector.parsers import build_collected_post
from x_finance_agent.collector.types import CollectedPost, TimelineSource


class XCollector:
    def __init__(self, context: BrowserContext) -> None:
        self._context = context

    async def collect_source(self, source: TimelineSource, limit: int = 20) -> list[CollectedPost]:
        page = await self._context.new_page()
        await page.goto(self._url_for(source), wait_until="domcontentloaded")
        snapshots = await self._collect_snapshots(page, limit)
        captured_at = datetime.now(UTC)
        return [build_collected_post(snapshot, source, captured_at) for snapshot in snapshots]

    async def _collect_snapshots(self, page: Page, limit: int) -> list[dict]:
        locator = page.locator("article[data-testid='tweet']")
        count = await locator.count()
        snapshots: list[dict] = []
        for index in range(min(limit, count)):
            card = locator.nth(index)
            snapshots.append(
                {
                    "status_href": await card.locator("a[href*='/status/']").first.get_attribute("href"),
                    "author_handle": (await card.locator("a[role='link']").nth(1).text_content() or "").replace("@", ""),
                    "author_name": (await card.locator("[data-testid='User-Name']").first.text_content() or "").split("@")[0].strip(),
                    "content_text": await card.locator("[data-testid='tweetText']").text_content() or "",
                    "urls": [],
                    "media": [],
                    "metrics": {},
                }
            )
        return snapshots

    def _url_for(self, source: TimelineSource) -> str:
        if source is TimelineSource.FOLLOWING:
            return "https://x.com/home?filter=following"
        if source is TimelineSource.FOR_YOU:
            return "https://x.com/home"
        return "https://x.com/i/lists"

