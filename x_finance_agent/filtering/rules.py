from x_finance_agent.filtering.schemas import RuleFilterResult

FINANCE_TERMS = {"fed", "etf", "earnings", "macro", "cpi", "yield", "guidance", "flows"}
NOISE_TERMS = {"moon", "lambo", "100x", "ape", "to the moon"}


def score_finance_signals(normalized_post: dict[str, object]) -> RuleFilterResult:
    text = str(normalized_post["normalized_text"]).lower()
    tickers = list(normalized_post.get("tickers_hint", []))
    finance_hits = sum(1 for term in FINANCE_TERMS if term in text)
    noise_hits = sum(1 for term in NOISE_TERMS if term in text)
    finance_score = min(100, finance_hits * 15 + len(tickers) * 30)
    signal_score = min(100, finance_hits * 12 + len(tickers) * 20)
    noise_score = min(100, noise_hits * 25)
    reason_tags = [term for term in FINANCE_TERMS if term in text][:4]
    return RuleFilterResult(
        finance_score=finance_score,
        signal_score=signal_score,
        noise_score=noise_score,
        reason_tags=reason_tags,
    )

