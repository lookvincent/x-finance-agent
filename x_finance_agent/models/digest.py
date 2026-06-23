from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from x_finance_agent.models.base import Base


class Digest(Base):
    __tablename__ = "digests"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    digest_type: Mapped[str] = mapped_column(String(20))
    digest_date: Mapped[str] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(255))
    content_markdown: Mapped[str] = mapped_column(Text)
    meta_json: Mapped[dict] = mapped_column(JSON)

