import pytest

from x_finance_agent.filtering.agent import FilterAgent


class FakeLLM:
    async def complete_json(self, prompt: str, schema):  # noqa: ANN001
        return schema(
            is_finance=True,
            asset_classes=["US_STOCK"],
            tickers=["QQQ"],
            finance_score=88,
            signal_score=79,
            noise_score=12,
            reason_tags=["macro", "etf_flow"],
        )


@pytest.mark.asyncio
async def test_filter_agent_returns_schema_validated_decision() -> None:
    decision = await FilterAgent(FakeLLM()).classify(
        {
            "normalized_text": "Fed cut odds rising and ETF flows point to stronger QQQ demand for $QQQ",
            "tickers_hint": ["QQQ"],
            "hashtags": [],
        }
    )

    assert decision.is_finance is True
    assert decision.tickers == ["QQQ"]
    assert decision.reason_tags == ["macro", "etf_flow"]

