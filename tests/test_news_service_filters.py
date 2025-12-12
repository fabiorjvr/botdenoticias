import pytest
from tests.helpers import trace
import services.news_service as news_service

class DummyResponse:
    def __init__(self, data):
        self._data = data
    def raise_for_status(self):
        return None
    def json(self):
        return self._data

@pytest.mark.asyncio
@trace(name="test_news_service_filters")
async def test_filters_blacklist_and_dedup(monkeypatch):
    async def fake_get(self, url, params=None, timeout=None):
        data = {
            "results": [
                {"title": "Fofoca do BBB", "description": "celebridade", "link": "http://a"},
                {"title": "PIB dos EUA cresce", "description": "dados oficiais", "link": "https://www.reuters.com/article/x"}
            ]
        }
        return DummyResponse(data)

    async def fake_is_duplicate(url):
        return False

    monkeypatch.setattr("httpx.AsyncClient.get", fake_get)
    monkeypatch.setattr("database.db.is_duplicate", fake_is_duplicate)
    items = await news_service.fetch_news()
    assert len(items) == 1
    assert items[0]["link"].startswith("https://www.reuters.com")
