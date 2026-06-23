from datetime import UTC, datetime

from x_finance_agent.collector.parsers import build_collected_comment, build_collected_post
from x_finance_agent.collector.types import TimelineSource


def test_build_collected_post_extracts_status_id_and_urls() -> None:
    post = build_collected_post(
        {
            "status_href": "/macro_view/status/19001",
            "author_handle": "macro_view",
            "author_name": "Macro View",
            "content_text": "NVDA demand is still strong. $NVDA",
            "urls": ["https://example.com"],
            "media": [],
            "metrics": {"like_count": 12, "reply_count": 2},
        },
        source_tab=TimelineSource.FOLLOWING,
        captured_at=datetime(2026, 6, 23, 8, 0, tzinfo=UTC),
    )

    assert post.post_id == "19001"
    assert post.author_handle == "macro_view"
    assert post.urls == ["https://example.com"]


def test_build_collected_comment_extracts_comment_id_and_author() -> None:
    comment = build_collected_comment(
        {
            "status_href": "/macro_view/status/19001/commenter/status/29001",
            "author_handle": "commenter",
            "author_name": "Commenter",
            "content_text": "Valuation is already stretched.",
            "metrics": {"like_count": 2},
        },
        captured_at=datetime(2026, 6, 23, 8, 0, tzinfo=UTC),
    )

    assert comment.comment_id == "29001"
    assert comment.author_handle == "commenter"
    assert comment.content_text == "Valuation is already stretched."

