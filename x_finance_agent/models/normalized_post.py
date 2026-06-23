from sqlalchemy import ForeignKey, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from x_finance_agent.models.base import Base


class NormalizedPost(Base):
    __tablename__ = "normalized_posts"
    __table_args__ = (UniqueConstraint("dedupe_key", name="uq_normalized_posts_dedupe_key"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    raw_post_id: Mapped[int] = mapped_column(ForeignKey("raw_posts.id", ondelete="CASCADE"))
    normalized_text: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(10), default="und")
    tickers_hint: Mapped[list] = mapped_column(JSON, default=list)
    hashtags: Mapped[list] = mapped_column(JSON, default=list)
    dedupe_key: Mapped[str] = mapped_column(String(64))

