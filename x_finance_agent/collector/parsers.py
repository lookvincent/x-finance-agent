from collections.abc import Mapping
from datetime import datetime
from typing import Any

from x_finance_agent.collector.types import CollectedPost, TimelineSource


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
        author_handle=str(snapshot["author_handle"]),
        author_name=str(snapshot["author_name"]),
        content_text=str(snapshot["content_text"]).strip(),
        captured_at=captured_at,
        metrics=dict(snapshot.get("metrics", {})),
        urls=list(snapshot.get("urls", [])),
        media=list(snapshot.get("media", [])),
    )

