import pytest
from tests.helpers import trace
import services.wpp_service as wpp_service

class PostCapture:
    def __init__(self):
        self.called = False
        self.url = None
        self.json = None
    async def __call__(self, url, json=None, timeout=None):
        self.called = True
        self.url = url
        self.json = json
        class R:
            def raise_for_status(self_inner):
                return None
            def json(self_inner):
                return {"ok": True}
        return R()

@pytest.mark.asyncio
@trace(name="test_wpp_service_endpoint")
async def test_send_message_builds_url(monkeypatch):
    cap = PostCapture()
    monkeypatch.setattr("httpx.AsyncClient.post", cap)
    await wpp_service.send_message("5511999999999@c.us", "Oi")
    assert cap.called
    assert "/api/default/send-message" in cap.url
