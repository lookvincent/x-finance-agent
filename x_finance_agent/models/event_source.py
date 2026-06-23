from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from x_finance_agent.models.base import Base


class EventSource(Base):
    __tablename__ = "event_sources"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id", ondelete="CASCADE"))
    source_type: Mapped[str] = mapped_column(String(20))
    source_ref_id: Mapped[str] = mapped_column(String(50))
    role: Mapped[str] = mapped_column(String(20))

