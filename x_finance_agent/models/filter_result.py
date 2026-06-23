from sqlalchemy import ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from x_finance_agent.models.base import Base


class FilterResult(Base):
    __tablename__ = "filter_results"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    normalized_post_id: Mapped[int] = mapped_column(ForeignKey("normalized_posts.id", ondelete="CASCADE"))
    is_finance: Mapped[bool]
    finance_score: Mapped[int]
    signal_score: Mapped[int]
    noise_score: Mapped[int]
    tickers_json: Mapped[list] = mapped_column(JSON, default=list)
    reason_tags: Mapped[list] = mapped_column(JSON, default=list)
    model_version: Mapped[str] = mapped_column(String(50))

