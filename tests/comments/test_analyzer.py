import pytest

from x_finance_agent.comments.analyzer import CommentAnalyzer


class FakeCommentLLM:
    async def complete_json(self, prompt: str, schema):  # noqa: ANN001
        return schema(
            consensus="mixed",
            top_supporting_points=["channel checks remain strong"],
            top_opposing_points=["valuation is already stretched"],
            corrections=["post overstates shipment growth"],
            misinformation_detected=True,
        )


@pytest.mark.asyncio
async def test_comment_analyzer_extracts_consensus_and_corrections() -> None:
    analysis = await CommentAnalyzer(FakeCommentLLM()).analyze(
        "NVDA demand is still strong",
        ["channel checks remain strong", "valuation is already stretched"],
    )

    assert analysis.consensus == "mixed"
    assert analysis.misinformation_detected is True
    assert analysis.corrections == ["post overstates shipment growth"]

