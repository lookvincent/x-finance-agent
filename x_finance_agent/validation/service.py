from enum import Enum


class EventStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    DISPROVEN = "disproven"
    MIXED = "mixed"
    STALE = "stale"


def advance_status(current: EventStatus, evidence: dict[str, bool]) -> EventStatus:
    if evidence.get("strong_counter_evidence"):
        return EventStatus.DISPROVEN
    if evidence.get("price_confirms") or evidence.get("news_confirms"):
        return EventStatus.CONFIRMED
    if evidence.get("mixed_signals"):
        return EventStatus.MIXED
    return current


class ValidationService:
    async def run_pending_validations(self) -> list[dict[str, str]]:
        return []

