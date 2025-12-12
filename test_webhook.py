import asyncio
import httpx
import json

async def test_webhook():
    """Testa o webhook do bot com 'atualiza ai'"""
    
    url = "http://localhost:8000/webhook"
    payload = {
        "event": "onMessage",
        "response": {
            "body": "atualiza ai",
            "from": "5511999999999@c.us"
        }
    }
    
    print("🧪 Testando webhook com 'atualiza ai'...")
    print(f"📤 Enviando payload: {json.dumps(payload, indent=2)}")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=30.0)
            print(f"📥 Resposta: {response.status_code}")
            print(f"📄 Conteúdo: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Webhook funcionando! Status: {result}")
            else:
                print(f"❌ Erro no webhook: {response.status_code}")
                
    except Exception as e:
        print(f"❌ Erro ao testar webhook: {e}")

if __name__ == "__main__":
    asyncio.run(test_webhook())