from x_finance_agent.config import Settings


def test_settings_support_cdp_endpoint_and_comment_limit() -> None:
    settings = Settings(
        APP_NAME="x-finance-agent",
        OPENAI_API_KEY="test-key",
        X_CDP_ENDPOINT="http://127.0.0.1:9222",
        X_COMMENTS_LIMIT="30",
    )

    assert settings.x_cdp_endpoint == "http://127.0.0.1:9222"
    assert settings.x_comments_limit == 30
