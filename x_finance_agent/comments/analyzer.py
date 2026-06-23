from x_finance_agent.extraction.schemas import CommentAnalysis


class CommentAnalyzer:
    def __init__(self, llm_client) -> None:  # noqa: ANN001
        self._llm_client = llm_client

    async def analyze(self, post_text: str, comments: list[str]) -> CommentAnalysis:
        if not comments:
            return CommentAnalysis(consensus="none")
        prompt = (
            "Analyze X reply comments for support, opposition, and corrections.\n"
            f"Post: {post_text}\n"
            f"Comments: {comments}\n"
            "Return JSON only."
        )
        return await self._llm_client.complete_json(prompt, CommentAnalysis)

