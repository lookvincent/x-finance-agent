from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class TimelineSource(str, Enum):
    FOLLOWING = "following"
    FOR_YOU = "for_you"
    AUTHOR_LIST = "author_list"


class CollectedPost(BaseModel):
    platform: str = "x"
    source_tab: TimelineSource
    post_id: str
    status_url: str | None = None
    author_handle: str
    author_name: str
    content_text: str
    posted_at: datetime | None = None
    captured_at: datetime
    metrics: dict[str, int] = Field(default_factory=dict)
    urls: list[str] = Field(default_factory=list)
    media: list[str] = Field(default_factory=list)


class CollectedComment(BaseModel):
    platform: str = "x"
    comment_id: str
    status_url: str | None = None
    author_handle: str
    author_name: str
    content_text: str
    posted_at: datetime | None = None
    captured_at: datetime
    metrics: dict[str, int] = Field(default_factory=dict)
