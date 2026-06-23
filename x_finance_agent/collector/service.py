import logging
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urljoin

from playwright.async_api import BrowserContext, Page

from x_finance_agent.collector.parsers import build_collected_comment, build_collected_post
from x_finance_agent.collector.types import CollectedComment, CollectedPost, TimelineSource

logger = logging.getLogger(__name__)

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
    def __init__(
        self,
        context: BrowserContext,
        *,
        base_url: str = "https://x.com",
        max_retries: int = 2,
        diagnostics_dir: Path | None = None,
    ) -> None:
        self._context = context
        self._base_url = base_url.rstrip("/")
        self._max_retries = max_retries
        self._diagnostics_dir = diagnostics_dir

    async def collect_source(self, source: TimelineSource, limit: int = 20) -> list[CollectedPost]:
        page = await self._get_or_create_page(self._url_for(source))
        snapshots = await self._evaluate_with_retries(
            page,
            TIMELINE_EVALUATION_SCRIPT,
            {"limit": limit},
            label=f"timeline-{source.value}",
        )
        captured_at = datetime.now(UTC)
        return [build_collected_post(snapshot, source, captured_at) for snapshot in snapshots]

    async def collect_comments(self, status_url: str, limit: int = 20) -> list[CollectedComment]:
        page = await self._get_or_create_page(self._normalize_status_url(status_url))
        await self._goto_with_retries(page, self._normalize_status_url(status_url))
        snapshots = await self._evaluate_with_retries(
            page,
            COMMENTS_EVALUATION_SCRIPT,
            {"limit": limit},
            label="comments",
        )
        captured_at = datetime.now(UTC)
        return [build_collected_comment(snapshot, captured_at) for snapshot in snapshots]

    async def _get_or_create_page(self, target_url: str) -> Page:
        page = self._find_existing_x_page()
        if page is None:
            page = await self._context.new_page()
        if not page.url.startswith(target_url):
            await self._goto_with_retries(page, target_url)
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

    async def _goto_with_retries(self, page: Page, target_url: str) -> None:
        last_error: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                await page.goto(target_url, wait_until="domcontentloaded")
                return
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                logger.warning("collector goto failed on attempt %s for %s: %s", attempt, target_url, exc)
        await self._capture_diagnostics(page, f"goto-{self._slugify(target_url)}")
        assert last_error is not None
        raise last_error

    async def _evaluate_with_retries(
        self,
        page: Page,
        script: str,
        arg: dict[str, object],
        *,
        label: str,
    ) -> list[dict]:
        last_error: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                return await page.evaluate(script, arg)
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                logger.warning("collector evaluate failed on attempt %s for %s: %s", attempt, label, exc)
        await self._capture_diagnostics(page, label)
        assert last_error is not None
        raise last_error

    async def _capture_diagnostics(self, page: Page, label: str) -> None:
        if self._diagnostics_dir is None or not hasattr(page, "screenshot"):
            return
        self._diagnostics_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{label}-{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}.png"
        path = self._diagnostics_dir / filename
        await page.screenshot(path=str(path), full_page=True)

    def _slugify(self, value: str) -> str:
        return "".join(char if char.isalnum() else "-" for char in value).strip("-").lower()
