from datetime import datetime

from sqlalchemy import DateTime, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from x_finance_agent.models.base import Base


class RawPost(Base):
    __tablename__ = "raw_posts"
    __table_args__ = (UniqueConstraint("platform", "post_id", name="uq_raw_posts_platform_post_id"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    platform: Mapped[str] = mapped_column(String(20))
    source_tab: Mapped[str] = mapped_column(String(30))
    post_id: Mapped[str] = mapped_column(String(40))
    author_handle: Mapped[str] = mapped_column(String(100))
    author_name: Mapped[str] = mapped_column(String(200))
    content_text: Mapped[str] = mapped_column(Text)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    captured_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    metrics_json: Mapped[dict] = mapped_column(JSON)
    urls_json: Mapped[list] = mapped_column(JSON)
    media_json: Mapped[list] = mapped_column(JSON)
    snapshot_status: Mapped[str] = mapped_column(String(30), default="complete")

