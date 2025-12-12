import pytest
from tests.helpers import trace
import utils.renderer as renderer

@pytest.mark.asyncio
@trace(name="test_renderer_output")
async def test_message_format(monkeypatch):
    async def fake_shorten(url):
        return "http://short"
    monkeypatch.setattr(renderer, "shorten_url", fake_shorten)
    data = [{
        "emoji_flag": "🇧🇷",
        "title_pt": "Selic mantém",
        "summary_pt": "BC mantém taxa em 10,5%.",
        "original_link": "http://long"
    }]
    text = await renderer.format_whatsapp_message(data)
    assert "Selic mantém" in text
    assert "http://short" in text
