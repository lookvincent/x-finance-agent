from x_finance_agent.extraction.schemas import ExtractedEvent
from x_finance_agent.filtering.schemas import FilterDecision


class EventExtractor:
    def __init__(self, llm_client) -> None:  # noqa: ANN001
        self._llm_client = llm_client

    async def extract(
        self,
        normalized_post: dict[str, object],
        decision: FilterDecision,
        comments: list[dict[str, object]],
    ) -> ExtractedEvent:
        prompt = (
            "Turn the following X finance post into a structured investment event.\n"
            f"Text: {normalized_post['normalized_text']}\n"
            f"Tickers: {decision.tickers}\n"
            f"Comments: {[comment['content_text'] for comment in comments]}\n"
            "Return schema-validated JSON only."
        )
        return await self._llm_client.complete_json(prompt, ExtractedEvent)

