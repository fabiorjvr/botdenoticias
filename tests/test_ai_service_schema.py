import pytest
from tests.helpers import trace
import services.ai_service as ai_service

class DummyMessage:
    def __init__(self, content):
        self.content = content

class DummyChoice:
    def __init__(self, content):
        self.message = DummyMessage(content)

class DummyCompletion:
    def __init__(self, content):
        self.choices = [DummyChoice(content)]

class DummyChatCompletions:
    async def create(self, **kwargs):
        content = '{"news": [{"emoji_flag": "🇺🇸", "title_pt": "PIB sobe", "summary_pt": "PIB dos EUA cresce 2%.", "original_link": "http://x"}]}'
        return DummyCompletion(content)

class DummyClient:
    def __init__(self, api_key=None):
        self.chat = type("Chat", (), {"completions": DummyChatCompletions()})()

@pytest.mark.asyncio
@trace(name="test_ai_service_schema")
async def test_llm_parsing(monkeypatch):
    monkeypatch.setattr(ai_service, "AsyncGroq", DummyClient)
    items = await ai_service.generate_summary([{"title": "x", "link": "http://x"}])
    assert isinstance(items, list)
    assert items[0]["title_pt"] == "PIB sobe"
