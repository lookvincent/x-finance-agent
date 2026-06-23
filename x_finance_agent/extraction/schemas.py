from pydantic import BaseModel, Field


class EvidenceQuote(BaseModel):
    source_type: str
    source_id: str
    summary: str


class ExtractedEvent(BaseModel):
    event_title: str
    event_type: str
    tickers: list[str]
    stance: str
    thesis: str
    logic_chain: list[str]
    confidence: float
    evidence_quotes: list[EvidenceQuote] = Field(default_factory=list)
    risk_flags: list[str] = Field(default_factory=list)


class CommentAnalysis(BaseModel):
    consensus: str
    top_supporting_points: list[str] = Field(default_factory=list)
    top_opposing_points: list[str] = Field(default_factory=list)
    corrections: list[str] = Field(default_factory=list)
    misinformation_detected: bool = False

