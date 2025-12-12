"""
RSS Service - Busca notícias via RSS Feeds
Async + Trace + Error Handling + Fallback
"""

import aiohttp
import feedparser
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
import re
from langwatch import trace
from dotenv import load_dotenv
import os

load_dotenv()

logger = logging.getLogger(__name__)

# RSS Feeds confiáveis de economia brasileira
RSS_FEEDS = {
    'infomoney': {
        'url': 'https://www.infomoney.com.br/feed/',
        'name': 'InfoMoney',
        'priority': 1,
        'category': 'economia'
    },
    'infomoney_economia': {
        'url': 'https://www.infomoney.com.br/economia/feed/',
        'name': 'InfoMoney Economia',
        'priority': 1,
        'category': 'economia'
    },
    'moneytimes': {
        'url': 'https://www.moneytimes.com.br/feed/',
        'name': 'Money Times',
        'priority': 1,
        'category': 'economia'
    },
    'moneytimes_empresas': {
        'url': 'https://www.moneytimes.com.br/categoria/empresas/feed/',
        'name': 'Money Times Empresas',
        'priority': 1,
        'category': 'empresas'
    },
    'investing': {
        'url': 'https://br.investing.com/rss/news.rss',
        'name': 'Investing.com',
        'priority': 1,
        'category': 'mercados'
    },
    'valor': {
        'url': 'https://valor.globo.com/rss/home/',
        'name': 'Valor Econômico',
        'priority': 2,
        'category': 'economia'
    },
    'estadao_economia': {
        'url': 'https://economia.estadao.com.br/rss',
        'name': 'Estadão Economia',
        'priority': 2,
        'category': 'economia'
    },
    'uol_economia': {
        'url': 'https://economia.uol.com.br/feed/index.xml',
        'name': 'UOL Economia',
        'priority': 2,
        'category': 'economia'
    },
    'mixvale': {
        'url': 'https://mixvale.com.br/feed/',
        'name': 'Mix Vale',
        'priority': 2,
        'category': 'regional'
    },
    'dgabc': {
        'url': 'https://dgabc.com.br/rss/economia',
        'name': 'Diário do Grande ABC',
        'priority': 2,
        'category': 'regional'
    }
}

# Palavras-chave para filtrar notícias de economia geral
ECONOMY_KEYWORDS = [
    'câmbio', 'dólar', 'euro', 'selic', 'taxa de juros', 'pib', 'inflação',
    'desemprego', 'igpm', 'juros futuros', 'varejo', 'fundos imobiliários',
    'ibovespa', 'ibov', 'b3', 'fiis', 'tesouro selic', 'tesouro ipca',
    'cdb', 'economia', 'mercado financeiro', 'bolsa de valores', 'ações',
    'banco central', 'bc', 'política monetária', 'crédito', 'juros',
    'bacen', 'petrobras', 'bbdc4', 'itau', 'santander', 'petra4'
]

class RSSService:
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.timeout = aiohttp.ClientTimeout(total=30)
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @trace(name="fetch_feed_async")
    async def fetch_feed_async(self, feed_config: Dict, keywords: List[str] = None) -> List[Dict]:
        """Busca notícias de um feed RSS específico"""
        url = feed_config['url']
        source_name = feed_config['name']
        
        try:
            logger.info(f"📡 Buscando RSS: {source_name}")
            
            async with self.session.get(url) as response:
                if response.status != 200:
                    logger.warning(f"❌ RSS {source_name} status {response.status}")
                    return []
                
                content = await response.read()
                feed = feedparser.parse(content)
                
                if not feed.entries:
                    logger.info(f"📭 RSS {source_name}: nenhuma entrada encontrada")
                    return []
                
                articles = []
                for entry in feed.entries[:15]:  # Limitar a 15 artigos por feed
                    article = self._parse_entry(entry, source_name)
                    if article and self._filter_article(article, keywords):
                        articles.append(article)
                
                logger.info(f"✅ {source_name}: {len(articles)} notícias")
                return articles
                
        except Exception as e:
            logger.error(f"❌ Erro ao buscar {source_name}: {str(e)}")
            return []
    
    def _parse_entry(self, entry, source_name: str) -> Optional[Dict]:
        """Parse de uma entrada RSS"""
        try:
            title = entry.get('title', '')
            link = entry.get('link', '')
            
            if not title or not link:
                return None
            
            # Data de publicação
            published = entry.get('published', '')
            pub_date = self._parse_date(published)
            
            # Descrição
            description = entry.get('description', '')
            if not description:
                description = entry.get('summary', '')
            
            # Limpar HTML da descrição
            description = re.sub(r'<[^>]+>', '', description)
            description = description.strip()[:300]  # Limitar a 300 chars
            
            return {
                'title': title.strip(),
                'link': link.strip(),
                'description': description,
                'published': pub_date,
                'source': source_name,
                'category': 'economia'
            }
            
        except Exception as e:
            logger.error(f"Erro ao parsear entrada: {str(e)}")
            return None
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse de data RSS"""
        try:
            # Tentar parse com timezone
            dt = datetime.strptime(date_str, '%a, %d %b %Y %H:%M:%S %z')
            return dt.replace(tzinfo=None)  # Remover timezone para consistência
        except:
            try:
                dt = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
                return dt.replace(tzinfo=None)
            except:
                return datetime.now().replace(tzinfo=None)
    
    def _filter_article(self, article: Dict, keywords: List[str] = None) -> bool:
        """Filtra artigos por palavras-chave"""
        if not keywords:
            return True
        
        text = f"{article['title']} {article['description']}".lower()
        return any(keyword.lower() in text for keyword in keywords)
    
    @trace(name="fetch_all_feeds_async")
    async def fetch_all_feeds_async(self, keywords: List[str] = None, priority_only: bool = False) -> List[Dict]:
        """Busca notícias de todos os feeds RSS"""
        all_articles = []
        
        # Ordenar por prioridade
        feeds = sorted(RSS_FEEDS.items(), key=lambda x: x[1]['priority'])
        
        if priority_only:
            feeds = [(k, v) for k, v in feeds if v['priority'] == 1]
        
        # Buscar feeds em paralelo
        tasks = []
        for feed_key, feed_config in feeds:
            task = self.fetch_feed_async(feed_config, keywords)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Consolidar resultados
        for result in results:
            if isinstance(result, list):
                all_articles.extend(result)
        
        # Remover duplicatas
        seen_links = set()
        unique_articles = []
        for article in all_articles:
            if article['link'] not in seen_links:
                seen_links.add(article['link'])
                unique_articles.append(article)
        
        # Ordenar por data (mais recente primeiro)
        unique_articles.sort(key=lambda x: x.get('published', datetime.now().replace(tzinfo=None)) or datetime.now().replace(tzinfo=None), reverse=True)
        
        logger.info(f"📊 Total de notícias únicas: {len(unique_articles)}")
        return unique_articles
    
    @trace(name="fetch_priority_sources_async")
    async def fetch_priority_sources_async(self, keywords: List[str] = None) -> List[Dict]:
        """Busca apenas fontes prioritárias (InfoMoney, Money Times, Investing.com)"""
        priority_feeds = {k: v for k, v in RSS_FEEDS.items() if v['priority'] == 1}
        
        all_articles = []
        tasks = []
        
        for feed_key, feed_config in priority_feeds.items():
            task = self.fetch_feed_async(feed_config, keywords)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, list):
                all_articles.extend(result)
        
        # Remover duplicatas e ordenar
        seen_links = set()
        unique_articles = []
        for article in all_articles:
            if article['link'] not in seen_links:
                seen_links.add(article['link'])
                unique_articles.append(article)
        
        unique_articles.sort(key=lambda x: x.get('published', datetime.now().replace(tzinfo=None)) or datetime.now().replace(tzinfo=None), reverse=True)
        
        return unique_articles


# Funções de conveniência para uso externo
@trace(name="get_rss_news")
async def get_rss_news(keywords: List[str] = None, max_results: int = 10) -> List[Dict]:
    """Função principal para buscar notícias via RSS"""
    async with RSSService() as service:
        articles = await service.fetch_all_feeds_async(keywords)
        return articles[:max_results]

@trace(name="get_priority_rss_news")
async def get_priority_rss_news(keywords: List[str] = None, max_results: int = 10) -> List[Dict]:
    """Busca apenas fontes prioritárias de economia"""
    async with RSSService() as service:
        articles = await service.fetch_priority_sources_async(keywords)
        return articles[:max_results]


# Teste standalone
async def test_rss():
    """Testa o serviço RSS"""
    print("🧪 TESTE RSS SERVICE")
    print("=" * 50)
    
    # Teste 1: Fontes prioritárias
    print("\n📰 Teste 1: Fontes prioritárias")
    articles = await get_priority_rss_news(max_results=10)
    print(f"✅ Encontradas: {len(articles)} notícias")
    
    for i, article in enumerate(articles[:5], 1):
        print(f"\n{i}. [{article['source']}] {article['title'][:60]}...")
        print(f"   🔗 {article['link'][:60]}...")
    
    # Teste 2: Com palavras-chave
    print(f"\n📰 Teste 2: Com palavras-chave 'dividendos'")
    articles = await get_priority_rss_news(keywords=['dividendos'], max_results=10)
    print(f"✅ Encontradas: {len(articles)} notícias")
    
    for i, article in enumerate(articles[:3], 1):
        print(f"\n{i}. [{article['source']}] {article['title']}")
        print(f"   🔗 {article['link']}")


if __name__ == "__main__":
    asyncio.run(test_rss())