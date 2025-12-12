"""
Teste específico com palavras-chave de economia geral
"""

import asyncio
from services.rss_service_async import get_priority_rss_news

async def test_economia_geral():
    print("🧪 TESTE ECONOMIA GERAL")
    print("=" * 60)
    
    # Palavras-chave de economia geral
    keywords = [
        'câmbio', 'dólar', 'euro', 'selic', 'taxa de juros', 'pib', 'inflação',
        'desemprego', 'igpm', 'juros futuros', 'varejo', 'fundos imobiliários',
        'ibovespa', 'ibov', 'b3', 'fiis', 'tesouro selic', 'tesouro ipca',
        'cdb', 'economia', 'mercado financeiro', 'bolsa de valores', 'ações',
        'banco central', 'bc', 'política monetária', 'crédito', 'juros',
        'bacen', 'petrobras', 'bbdc4', 'itau', 'santander', 'petra4'
    ]
    
    print(f"📊 Buscando com {len(keywords)} palavras-chave diferentes...")
    
    articles = await get_priority_rss_news(keywords=keywords, max_results=15)
    
    print(f"\n✅ Encontradas: {len(articles)} notícias")
    
    # Agrupar por temas
    temas = {
        'câmbio/dólar': ['câmbio', 'dólar', 'euro'],
        'juros/selic': ['selic', 'taxa de juros', 'juros', 'juros futuros'],
        'mercado/ações': ['ibovespa', 'ibov', 'b3', 'ações', 'bolsa'],
        'indicadores': ['pib', 'inflação', 'desemprego', 'igpm'],
        'bancos': ['itau', 'santander', 'bbdc4', 'petra4'],
        'investimentos': ['fiis', 'tesouro', 'cdb', 'fundos']
    }
    
    # Mostrar notícias por tema
    for tema, palavras in temas.items():
        print(f"\n📈 {tema.upper()}:")
        encontradas = []
        
        for article in articles:
            titulo = article['title'].lower()
            if any(palavra in titulo for palavra in palavras):
                encontradas.append(article)
        
        if encontradas:
            for i, article in enumerate(encontradas[:3], 1):
                print(f"  {i}. [{article['source']}] {article['title']}")
        else:
            print("  ℹ️ Nenhuma notícia encontrada para este tema")
    
    # Mostrar todas as notícias no final
    print(f"\n📰 TODAS AS NOTÍCIAS:")
    for i, article in enumerate(articles, 1):
        print(f"{i:2d}. [{article['source']}] {article['title']}")
        print(f"    🔗 {article['link']}")
        print()

if __name__ == "__main__":
    asyncio.run(test_economia_geral())