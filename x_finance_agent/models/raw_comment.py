from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from x_finance_agent.models.base import Base


class RawComment(Base):
    __tablename__ = "raw_comments"
    __table_args__ = (UniqueConstraint("post_id", "comment_id", name="uq_raw_comments_post_id_comment_id"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("raw_posts.id", ondelete="CASCADE"))
    comment_id: Mapped[str] = mapped_column(String(40))
    author_handle: Mapped[str] = mapped_column(String(100))
    content_text: Mapped[str] = mapped_column(Text)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    metrics_json: Mapped[dict] = mapped_column(JSON)

