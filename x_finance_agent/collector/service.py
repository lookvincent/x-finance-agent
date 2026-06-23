from datetime import UTC, datetime
from urllib.parse import urljoin

from playwright.async_api import BrowserContext, Page

from x_finance_agent.collector.parsers import build_collected_comment, build_collected_post
from x_finance_agent.collector.types import CollectedComment, CollectedPost, TimelineSource

TIMELINE_EVALUATION_SCRIPT = """
({ limit }) => {
  const cards = Array.from(document.querySelectorAll("article[data-testid='tweet']")).slice(0, limit);
  return cards.map((card) => {
    const statusLink = card.querySelector("a[href*='/status/']");
    const statusHref = statusLink?.getAttribute("href") ?? "";
    const tweetText = card.querySelector("[data-testid='tweetText']")?.innerText ?? "";
    const userName = card.querySelector("[data-testid='User-Name']")?.innerText ?? "";
    const handle = statusHref.split("/").filter(Boolean)[0] ?? "";
    const timeValue = card.querySelector("time")?.getAttribute("datetime");
    const urls = Array.from(card.querySelectorAll("a[href]"))
      .map((node) => node.getAttribute("href"))
      .filter((href) => href && href.startsWith("http"));
    return {
      __X_FINANCE_AGENT_TIMELINE__: true,
      status_href: statusHref,
      author_handle: handle,
      author_name: userName.split("\\n")[0].trim(),
      content_text: tweetText,
      posted_at: timeValue,
      urls: Array.from(new Set(urls)),
      media: [],
      metrics: {},
    };
  }).filter((item) => item.status_href && item.content_text);
}
"""

COMMENTS_EVALUATION_SCRIPT = """
({ limit }) => {
  const cards = Array.from(document.querySelectorAll("article[data-testid='tweet']")).slice(1, limit + 1);
  return cards.map((card) => {
    const statusLink = card.querySelector("a[href*='/status/']");
    const statusHref = statusLink?.getAttribute("href") ?? "";
    const tweetText = card.querySelector("[data-testid='tweetText']")?.innerText ?? "";
    const userName = card.querySelector("[data-testid='User-Name']")?.innerText ?? "";
    const handle = statusHref.split("/").filter(Boolean)[0] ?? "";
    const timeValue = card.querySelector("time")?.getAttribute("datetime");
    return {
      __X_FINANCE_AGENT_COMMENTS__: true,
      status_href: statusHref,
      author_handle: handle,
      author_name: userName.split("\\n")[0].trim(),
      content_text: tweetText,
      posted_at: timeValue,
      metrics: {},
    };
  }).filter((item) => item.status_href && item.content_text);
}
"""


class XCollector:
    def __init__(self, context: BrowserContext, *, base_url: str = "https://x.com") -> None:
        self._context = context
        self._base_url = base_url.rstrip("/")

    async def collect_source(self, source: TimelineSource, limit: int = 20) -> list[CollectedPost]:
        page = await self._get_or_create_page(self._url_for(source))
        snapshots = await page.evaluate(TIMELINE_EVALUATION_SCRIPT, {"limit": limit})
        captured_at = datetime.now(UTC)
        return [build_collected_post(snapshot, source, captured_at) for snapshot in snapshots]

    async def collect_comments(self, status_url: str, limit: int = 20) -> list[CollectedComment]:
        page = await self._get_or_create_page(self._normalize_status_url(status_url))
        await page.goto(self._normalize_status_url(status_url), wait_until="domcontentloaded")
        snapshots = await page.evaluate(COMMENTS_EVALUATION_SCRIPT, {"limit": limit})
        captured_at = datetime.now(UTC)
        return [build_collected_comment(snapshot, captured_at) for snapshot in snapshots]

    async def _get_or_create_page(self, target_url: str) -> Page:
        page = self._find_existing_x_page()
        if page is None:
            page = await self._context.new_page()
        if not page.url.startswith(target_url):
            await page.goto(target_url, wait_until="domcontentloaded")
        return page

    def _find_existing_x_page(self) -> Page | None:
        for page in getattr(self._context, "pages", []):
            if page.url.startswith(self._base_url):
                return page
        return None

    def _url_for(self, source: TimelineSource) -> str:
        if source is TimelineSource.FOLLOWING:
            return f"{self._base_url}/home?filter=following"
        if source is TimelineSource.FOR_YOU:
            return f"{self._base_url}/home"
        return f"{self._base_url}/i/lists"

    def _normalize_status_url(self, status_url: str) -> str:
        if status_url.startswith("http://") or status_url.startswith("https://"):
            return status_url
        return urljoin(f"{self._base_url}/", status_url.lstrip("/"))
