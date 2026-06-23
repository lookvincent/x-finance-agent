import pytest
from httpx import ASGITransport, AsyncClient

from x_finance_agent.main import build_app


@pytest.mark.asyncio
async def test_healthcheck_returns_ok() -> None:
    app = build_app()
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

