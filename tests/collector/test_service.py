from pathlib import Path

import pytest

from x_finance_agent.collector.service import XCollector
from x_finance_agent.collector.types import TimelineSource


TIMELINE_SNAPSHOTS = [
    {
        "status_href": "/macro_view/status/19001",
        "author_handle": "macro_view",
        "author_name": "Macro View",
        "content_text": "NVDA demand is still strong. $NVDA",
        "posted_at": "2026-06-23T07:30:00+00:00",
        "urls": ["https://example.com"],
        "media": [],
        "metrics": {"like_count": 12, "reply_count": 2},
    }
]

COMMENT_SNAPSHOTS = [
    {
        "status_href": "/commenter/status/29001",
        "author_handle": "commenter",
        "author_name": "Commenter",
        "content_text": "Valuation is already stretched.",
        "posted_at": "2026-06-23T07:45:00+00:00",
        "metrics": {"like_count": 2},
    }
]


class FakePage:
    def __init__(self, url: str = "https://x.com/home", *, evaluate_results=None) -> None:  # noqa: ANN001
        self.url = url
        self.goto_calls: list[tuple[str, str]] = []
        self.evaluate_calls: list[tuple[str, dict[str, object]]] = []
        self.screenshot_calls: list[str] = []
        self._evaluate_results = list(evaluate_results or [])

    async def goto(self, url: str, wait_until: str = "domcontentloaded") -> None:
        self.url = url
        self.goto_calls.append((url, wait_until))

    async def evaluate(self, script: str, arg: dict[str, object]):  # noqa: ANN401
        self.evaluate_calls.append((script, arg))
        if self._evaluate_results:
            result = self._evaluate_results.pop(0)
            if isinstance(result, Exception):
                raise result
            return result
        if "__X_FINANCE_AGENT_COMMENTS__" in script:
            return COMMENT_SNAPSHOTS[: int(arg["limit"])]
        return TIMELINE_SNAPSHOTS[: int(arg["limit"])]

    async def screenshot(self, path: str, full_page: bool = True) -> None:  # noqa: ARG002
        self.screenshot_calls.append(path)


class FakeContext:
    def __init__(self, pages: list[FakePage] | None = None) -> None:
        self.pages = pages or []
        self.new_page_calls = 0

    async def new_page(self) -> FakePage:
        self.new_page_calls += 1
        page = FakePage(url="about:blank")
        self.pages.append(page)
        return page


@pytest.mark.asyncio
async def test_collect_source_reuses_existing_x_tab() -> None:
    existing_page = FakePage(url="https://x.com/home")
    collector = XCollector(FakeContext(pages=[existing_page]))

    posts = await collector.collect_source(TimelineSource.FOR_YOU, limit=1)

    assert len(posts) == 1
    assert collector._context.new_page_calls == 0
    assert existing_page.evaluate_calls


@pytest.mark.asyncio
async def test_collect_comments_uses_status_url_and_returns_comments() -> None:
    existing_page = FakePage(url="https://x.com/home")
    collector = XCollector(FakeContext(pages=[existing_page]))

    comments = await collector.collect_comments("https://x.com/macro_view/status/19001", limit=1)

    assert len(comments) == 1
    assert comments[0].comment_id == "29001"
    assert existing_page.goto_calls[-1][0] == "https://x.com/macro_view/status/19001"
    assert "__X_FINANCE_AGENT_COMMENTS__" in existing_page.evaluate_calls[-1][0]


@pytest.mark.asyncio
async def test_collect_source_retries_transient_evaluate_failures(tmp_path: Path) -> None:
    page = FakePage(
        url="https://x.com/home",
        evaluate_results=[RuntimeError("temporary failure"), TIMELINE_SNAPSHOTS],
    )
    collector = XCollector(
        FakeContext(pages=[page]),
        diagnostics_dir=tmp_path,
        max_retries=2,
    )

    posts = await collector.collect_source(TimelineSource.FOR_YOU, limit=1)

    assert len(posts) == 1
    assert len(page.evaluate_calls) == 2
    assert page.screenshot_calls == []


@pytest.mark.asyncio
async def test_collect_comments_captures_screenshot_when_retries_exhausted(tmp_path: Path) -> None:
    page = FakePage(
        url="https://x.com/home",
        evaluate_results=[RuntimeError("fail 1"), RuntimeError("fail 2")],
    )
    collector = XCollector(
        FakeContext(pages=[page]),
        diagnostics_dir=tmp_path,
        max_retries=2,
    )

    with pytest.raises(RuntimeError, match="fail 2"):
        await collector.collect_comments("https://x.com/macro_view/status/19001", limit=1)

    assert len(page.evaluate_calls) == 2
    assert len(page.screenshot_calls) == 1
    assert page.screenshot_calls[0].endswith(".png")
