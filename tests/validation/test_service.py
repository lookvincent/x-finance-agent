from x_finance_agent.validation.service import EventStatus, advance_status


def test_advance_status_marks_event_confirmed_when_supporting_evidence_is_present() -> None:
    next_status = advance_status(
        EventStatus.PENDING,
        {"price_confirms": True, "news_confirms": False, "strong_counter_evidence": False},
    )

    assert next_status is EventStatus.CONFIRMED

