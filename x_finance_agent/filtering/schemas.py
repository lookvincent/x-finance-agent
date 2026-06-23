from pydantic import BaseModel, Field


class RuleFilterResult(BaseModel):
    finance_score: int
    signal_score: int
    noise_score: int
    reason_tags: list[str] = Field(default_factory=list)


class FilterDecision(BaseModel):
    is_finance: bool
    asset_classes: list[str]
    tickers: list[str]
    finance_score: int
    signal_score: int
    noise_score: int
    reason_tags: list[str]

