from collections.abc import Mapping
from datetime import datetime
from typing import Any

from x_finance_agent.collector.types import CollectedComment, CollectedPost, TimelineSource


def build_collected_post(
    snapshot: Mapping[str, Any],
    source_tab: TimelineSource,
    captured_at: datetime,
) -> CollectedPost:
    status_href = str(snapshot["status_href"]).rstrip("/")
    post_id = status_href.rsplit("/", 1)[-1]
    return CollectedPost(
        source_tab=source_tab,
        post_id=post_id,
        status_url=status_href,
        author_handle=str(snapshot["author_handle"]),
        author_name=str(snapshot["author_name"]),
        content_text=str(snapshot["content_text"]).strip(),
        posted_at=_parse_snapshot_datetime(snapshot.get("posted_at")),
        captured_at=captured_at,
        metrics=dict(snapshot.get("metrics", {})),
        urls=list(snapshot.get("urls", [])),
        media=list(snapshot.get("media", [])),
    )


def build_collected_comment(
    snapshot: Mapping[str, Any],
    captured_at: datetime,
) -> CollectedComment:
    status_href = str(snapshot["status_href"]).rstrip("/")
    comment_id = status_href.rsplit("/", 1)[-1]
    return CollectedComment(
        comment_id=comment_id,
        status_url=status_href,
        author_handle=str(snapshot["author_handle"]),
        author_name=str(snapshot["author_name"]),
        content_text=str(snapshot["content_text"]).strip(),
        posted_at=_parse_snapshot_datetime(snapshot.get("posted_at")),
        captured_at=captured_at,
        metrics=dict(snapshot.get("metrics", {})),
    )


def _parse_snapshot_datetime(value: Any) -> datetime | None:
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value))

