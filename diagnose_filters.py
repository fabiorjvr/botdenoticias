import asyncio
import httpx
from config import settings
from services.news_service import BLACKLIST, ALLOWED_DOMAINS_STRICT, ALLOWED_DOMAINS_SECONDARY

async def diagnose():
    print("=== INICIANDO DIAGNÓSTICO DE FILTROS (GNEWS) ===")
    
    url = "https://gnews.io/api/v4/search"
    countries = ["br", "us", "cn"]
    raw_news = []
    
    async with httpx.AsyncClient() as client:
        tasks = []
        for country in countries:
            params = {
                "apikey": settings.GNEWS_API_KEY,
                "q": "economia OR negócios OR mercado OR financeiro OR business OR economy",
                "lang": "pt" if country == "br" else "en",
                "country": country,
                "max": 10,
                "sortby": "publishedAt"
            }
            print(f"Consultando GNews ({country})...")
            tasks.append(client.get(url, params=params, timeout=10.0))
        
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, response in enumerate(responses):
            country = countries[i]
            if isinstance(response, Exception):
                print(f"   ERRO ({country}): {response}")
                continue
            
            if response.status_code == 200:
                data = response.json()
                articles = data.get("articles", [])
                print(f"   Sucesso ({country}): {len(articles)} artigos.")
                for a in articles:
                    a["origin_country"] = country
                raw_news.extend(articles)
            else:
                print(f"   Falha ({country}): {response.status_code} - {response.text}")

    print(f"\nTotal bruto coletado: {len(raw_news)}")

    if not raw_news:
        print("   AVISO: Nenhum item retornado.")
        return

    print("\n2. Analisando itens individualmente (Amostra 20):")
    approved_count = 0
    
    for i, item in enumerate(raw_news[:20], 1):
        title = item.get("title", "").lower()
        desc = (item.get("description") or "").lower()
        link = item.get("url", "")
        source_name = item.get("source", {}).get("name")
        
        print(f"\n   Item #{i}: {item.get('title')}")
        print(f"     Link: {link}")
        print(f"     Source: {source_name}")
        
        # Check Blacklist
        blacklist_hit = None
        for bad in BLACKLIST:
            if bad in title or bad in desc:
                blacklist_hit = bad
                break
        
        if blacklist_hit:
            print(f"     ❌ REJEITADO (Blacklist): '{blacklist_hit}' encontrado.")
            continue
            
        # Check Domain (strict or secondary)
        domain_match = False
        for d in ALLOWED_DOMAINS_STRICT:
            if d in link:
                domain_match = True
                break
        if not domain_match:
            for d in ALLOWED_DOMAINS_SECONDARY:
                if d in link:
                    domain_match = True
                    break
        
        if not domain_match:
            print(f"     ❌ REJEITADO (Domínio fora da lista): {link}")
            continue
            
        print("     ✅ APROVADO")
        approved_count += 1
        
    print(f"\n=== RESUMO: {approved_count} de {len(raw_news)} (amostra) aprovados. ===")

if __name__ == "__main__":
    asyncio.run(diagnose())
