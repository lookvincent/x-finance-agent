from datetime import datetime

from sqlalchemy import DateTime, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from x_finance_agent.models.base import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    primary_post_id: Mapped[int]
    event_title: Mapped[str] = mapped_column(String(255))
    event_type: Mapped[str] = mapped_column(String(50))
    stance: Mapped[str] = mapped_column(String(20))
    thesis: Mapped[str] = mapped_column(Text)
    logic_chain_json: Mapped[list] = mapped_column(JSON)
    tickers_json: Mapped[list] = mapped_column(JSON)
    confidence: Mapped[float]
    status: Mapped[str] = mapped_column(String(20), default="pending")
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

