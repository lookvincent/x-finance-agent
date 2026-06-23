from x_finance_agent.filtering.rules import score_finance_signals


def test_score_finance_signals_prefers_posts_with_tickers_and_macro_terms() -> None:
    result = score_finance_signals(
        {
            "normalized_text": "Fed cut odds rising and ETF flows point to stronger QQQ demand for $QQQ",
            "tickers_hint": ["QQQ"],
            "hashtags": [],
        }
    )

    assert result.finance_score >= 70
    assert result.signal_score >= 50
    assert result.noise_score <= 30

