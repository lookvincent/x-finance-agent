from pydantic import BaseModel

from x_finance_agent.filtering.rules import score_finance_signals
from x_finance_agent.filtering.schemas import FilterDecision


class FilterDecisionPayload(BaseModel):
    is_finance: bool
    asset_classes: list[str]
    tickers: list[str]
    finance_score: int
    signal_score: int
    noise_score: int
    reason_tags: list[str]


class FilterAgent:
    def __init__(self, llm_client) -> None:  # noqa: ANN001
        self._llm_client = llm_client

    async def classify(self, normalized_post: dict[str, object]) -> FilterDecision:
        rule_result = score_finance_signals(normalized_post)
        if rule_result.finance_score < 40 or rule_result.noise_score >= 80:
            return FilterDecision(
                is_finance=False,
                asset_classes=[],
                tickers=list(normalized_post.get("tickers_hint", [])),
                finance_score=rule_result.finance_score,
                signal_score=rule_result.signal_score,
                noise_score=rule_result.noise_score,
                reason_tags=rule_result.reason_tags,
            )

        prompt = (
            "Classify the following X post for finance relevance.\n"
            f"Text: {normalized_post['normalized_text']}\n"
            f"Ticker hints: {normalized_post.get('tickers_hint', [])}\n"
            "Return structured JSON only."
        )
        payload = await self._llm_client.complete_json(prompt, FilterDecisionPayload)
        return FilterDecision(**payload.model_dump())

