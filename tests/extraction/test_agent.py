import pytest

from x_finance_agent.extraction.agent import EventExtractor
from x_finance_agent.filtering.schemas import FilterDecision


class FakeLLM:
    async def complete_json(self, prompt: str, schema):  # noqa: ANN001
        return schema(
            event_title="Fed cut odds rise",
            event_type="macro",
            tickers=["QQQ"],
            stance="bullish",
            thesis="Lower inflation expectations support growth assets.",
            logic_chain=["inflation cools", "cuts become more likely", "growth assets rerate"],
            confidence=0.78,
            evidence_quotes=[{"source_type": "post", "source_id": "19001", "summary": "post mentions falling inflation"}],
            risk_flags=["needs_confirmation"],
        )


@pytest.mark.asyncio
async def test_event_extractor_returns_structured_event() -> None:
    decision = FilterDecision(
        is_finance=True,
        asset_classes=["US_STOCK"],
        tickers=["QQQ"],
        finance_score=88,
        signal_score=80,
        noise_score=10,
        reason_tags=["macro"],
    )
    event = await EventExtractor(FakeLLM()).extract(
        {"post_id": "19001", "normalized_text": "Fed cut odds rise. $QQQ", "tickers_hint": ["QQQ"]},
        decision,
        [{"comment_id": "c1", "content_text": "This lines up with recent CPI prints"}],
    )

    assert event.event_title == "Fed cut odds rise"
    assert event.tickers == ["QQQ"]
    assert event.stance == "bullish"

