import pytest
from tests.helpers import trace
from main import app
import httpx
from httpx import ASGITransport

@pytest.mark.asyncio
@trace(name="test_fastapi_webhook")
async def test_webhook_processing():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {"event": "onMessage", "response": {"body": "atualiza ai", "from": "5511999999999@c.us"}}
        r = await client.post("/webhook", json=payload)
        assert r.status_code == 200
        assert r.json()["status"] == "processing"
