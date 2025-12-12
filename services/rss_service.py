"""
Serviço RSS Feed - Baseado no DICACLAUDE.TXT
Usa feedparser para buscar notícias de fontes confiáveis
Gratuito, sem rate limits, direto da fonte
"""

import feedparser
import aiohttp
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
from urllib.parse import quote
from langwatch import trace

logger = logging.getLogger(__name__)


class RSSService:
    """Serviço para buscar notícias via RSS Feeds de fontes brasileiras"""
    
    # URLs dos RSS Feeds (verificadas e funcionais)
    RSS_FEEDS = {
        'infomoney': {
            'url': 'https://www.infomoney.com.br/feed/',
            'name': 'InfoMoney',
            'priority': 1
        },
        'infomoney_economia': {
            'url': 'https://www.infomoney.com.br/economia/feed/',
            'name': 'InfoMoney Economia',
            'priority': 1
        },
        'moneytimes': {
            'url': 'https://www.moneytimes.com.br/feed/',
            'name': 'Money Times',
            'priority': 1
        },
        'moneytimes_empresas': {
            'url': 'https://www.moneytimes.com.br/categoria/empresas/feed/',
            'name': 'Money Times Empresas',
            'priority': 1
        },
        'investing': {
            'url': 'https://br.investing.com/rss/news.rss',
            'name': 'Investing.com',
            'priority': 1
        },
        'valor': {
            'url': 'https://valor.globo.com/rss/home/',
            'name': 'Valor Econômico',
            'priority': 2
        },
        'estadao_economia': {
            'url': 'https://economia.estadao.com.br/rss',
            'name': 'Estadão Economia',
            'priority': 2
        },
        'uol_economia': {
            'url': 'https://economia.uol.com.br/feed/index.xml',
            'name': 'UOL Economia',
            'priority': 2
        }
    }
    
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
    
    @trace(name="fetch_rss_feed_async")
    async def fetch_feed_async(self, session: aiohttp.ClientSession, feed_config: Dict) -> List[Dict]:
        """Busca notícias de um feed RSS específico de forma assíncrona"""
        try:
            logger.info(f"📡 Buscando RSS: {feed_config['name']}")
            
            # Headers para evitar bloqueio
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            async with session.get(feed_config['url'], headers=headers, timeout=self.timeout) as response:
                if response.status != 200:
                    logger.warning(f"❌ RSS {feed_config['name']} status {response.status}")
                    return []
                
                content = await response.text()
                
                # Parse com feedparser
                feed = feedparser.parse(content)
                
                if feed.bozo:
                    logger.warning(f"⚠️ RSS {feed_config['name']} com erros: {feed.bozo_exception}")
                
                articles = []
                for entry in feed.entries[:10]:  # Limita a 10 por feed
                    try:
                        article = self._parse_entry(entry, feed_config['name'])
                        if article:
                            articles.append(article)
                    except Exception as e:
                        logger.error(f"❌ Erro ao parsear entrada: {e}")
                        continue
                
                logger.info(f"✅ {feed_config['name']}: {len(articles)} notícias")
                return articles
                
        except asyncio.TimeoutError:
            logger.error(f"⏰ Timeout em {feed_config['name']}")
            return []
        except Exception as e:
            logger.error(f"❌ Erro em {feed_config['name']}: {e}")
            return []
    
    def _parse_entry(self, entry, source_name: str) -> Optional[Dict]:
        """Parse uma entrada do RSS feed"""
        try:
            # Extrai título
            title = entry.get('title', '').strip()
            if not title:
                return None
            
            # Extrai link
            link = entry.get('link', '').strip()
            if not link:
                return None
            
            # Extrai descrição/resumo
            description = (
                entry.get('summary', '') or 
                entry.get('description', '') or 
                ''
            )
            
            # Remove HTML tags
            import re
            description = re.sub(r'<[^>]+>', '', description).strip()
            description = description[:200] + '...' if len(description) > 200 else description
            
            # Extrai data de publicação
            pub_date = entry.get('published') or entry.get('updated')
            published_at = datetime.now().isoformat()
            
            if pub_date:
                try:
                    # Tenta diferentes formatos de data
                    from dateutil import parser as date_parser
                    dt = date_parser.parse(pub_date)
                    published_at = dt.isoformat()
                except:
                    pass
            
            # Extrai autor
            author = entry.get('author', 'Redação')
            
            return {
                'title': title,
                'url': link,
                'description': description,
                'link': link,  # Alias para compatibilidade
                'source': source_name,
                'source_id': source_name.lower().replace(' ', '_'),
                'published_at': published_at,
                'pubDate': published_at,  # Alias para compatibilidade
                'author': author,
                'origin_country': 'br',  # Prioridade Brasil
                'priority': 1
            }
            
        except Exception as e:
            logger.error(f"❌ Erro ao parsear entrada: {e}")
            return None
    
    @trace(name="fetch_all_rss_async")
    async def fetch_all_feeds_async(self, query: Optional[str] = None, max_age_hours: int = 48) -> List[Dict]:
        """Busca notícias de todos os feeds RSS de forma assíncrona"""
        
        logger.info(f"🔍 Buscando todos os RSS feeds (query: {query})")
        
        # Ordena feeds por prioridade
        sorted_feeds = sorted(
            self.RSS_FEEDS.items(),
            key=lambda x: x[1]['priority']
        )
        
        # Buscar feeds em paralelo
        async with aiohttp.ClientSession() as session:
            tasks = []
            for feed_id, feed_info in sorted_feeds:
                tasks.append(self.fetch_feed_async(session, feed_info))
            
            # Executar em paralelo
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Consolidar resultados
            all_articles = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"❌ Erro no feed {sorted_feeds[i][1]['name']}: {result}")
                    continue
                
                if isinstance(result, list):
                    all_articles.extend(result)
            
            logger.info(f"📊 Total bruto: {len(all_articles)} notícias")
            
            # Filtra por idade
            if max_age_hours > 0:
                cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
                filtered_articles = []
                
                for article in all_articles:
                    try:
                        from dateutil import parser as date_parser
                        pub_date = date_parser.parse(article['published_at'])
                        if pub_date >= cutoff_time:
                            filtered_articles.append(article)
                    except:
                        # Se não conseguir parsear, inclui mesmo assim
                        filtered_articles.append(article)
                
                all_articles = filtered_articles
                logger.info(f"📅 Filtrado por idade ({max_age_hours}h): {len(all_articles)}")
            
            # Filtra por query se fornecida
            if query:
                query_lower = query.lower()
                filtered_articles = []
                
                for article in all_articles:
                    title_match = query_lower in article['title'].lower()
                    desc_match = query_lower in article['description'].lower()
                    
                    if title_match or desc_match:
                        filtered_articles.append(article)
                
                all_articles = filtered_articles
                logger.info(f"🔍 Filtrado por query '{query}': {len(all_articles)}")
            
            # Ordena por data (mais recentes primeiro)
            try:
                all_articles.sort(key=lambda x: x['published_at'], reverse=True)
            except:
                pass
            
            logger.info(f"✅ Final: {len(all_articles)} notícias")
            return all_articles
    
    @trace(name="fetch_priority_rss_async")
    async def fetch_priority_sources_async(self, max_articles: int = 15) -> List[Dict]:
        """Busca apenas das fontes prioritárias (InfoMoney, Money Times, Investing)"""
        
        priority_feeds = {
            k: v for k, v in self.RSS_FEEDS.items()
            if v['priority'] == 1
        }
        
        logger.info(f"🎯 Buscando fontes prioritárias: {len(priority_feeds)} feeds")
        
        async with aiohttp.ClientSession() as session:
            tasks = []
            for feed_id, feed_info in priority_feeds.items():
                tasks.append(self.fetch_feed_async(session, feed_info))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            all_articles = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"❌ Erro em {priority_feeds[list(priority_feeds.keys())[i]]['name']}: {result}")
                    continue
                
                if isinstance(result, list):
                    all_articles.extend(result)
            
            # Ordena por data e limita
            try:
                all_articles.sort(key=lambda x: x['published_at'], reverse=True)
            except:
                pass
            
            logger.info(f"✅ Fontes prioritárias: {len(all_articles)} notícias")
            return all_articles[:max_articles]


# ===== FUNÇÕES DE INTEGRAÇÃO =====

@trace(name="get_rss_news")
async def get_rss_news(query: Optional[str] = None, max_results: int = 10) -> List[Dict]:
    """
    Função principal para buscar notícias via RSS
    Prioriza fontes brasileiras de economia
    """
    rss_service = RSSService()
    
    # Se não houver query específica, busca das fontes prioritárias
    if not query:
        articles = await rss_service.fetch_priority_sources_async(max_results)
    else:
        articles = await rss_service.fetch_all_feeds_async(query=query, max_age_hours=48)
    
    return articles[:max_results]


@trace(name="get_priority_rss_news")
async def get_priority_rss_news(keywords: List[str] = None) -> List[Dict]:
    """
    Busca notícias prioritárias com palavras-chave específicas
    """
    if keywords is None:
        keywords = [
            "dividendos", "JCP", "juros sobre capital próprio",
            "Neoenergia", "Alpargatas", "Hypera", "Bmg",
            "Ibovespa", "dólar", "economia", "mercado", "financeiro"
        ]
    
    # Busca sem filtro primeiro para ter mais resultados
    rss_service = RSSService()
    all_articles = await rss_service.fetch_priority_sources_async(max_articles=20)
    
    if not keywords:
        return all_articles
    
    # Filtra por palavras-chave
    filtered_articles = []
    keywords_lower = [kw.lower() for kw in keywords]
    
    for article in all_articles:
        title_lower = article.get('title', '').lower()
        desc_lower = article.get('description', '').lower()
        
        # Verifica se alguma palavra-chave aparece
        if any(keyword in title_lower or keyword in desc_lower for keyword in keywords_lower):
            filtered_articles.append(article)
    
    logger.info(f"🔍 Filtrado por keywords: {len(filtered_articles)} notícias")
    return filtered_articles


# ===== TESTE =====
if __name__ == "__main__":
    async def test_rss():
        print("🧪 TESTE RSS SERVICE")
        print("=" * 50)
        
        # Teste 1: Fontes prioritárias
        print("\n📰 Teste 1: Fontes prioritárias")
        articles = await get_rss_news(max_results=5)
        print(f"✅ Encontradas: {len(articles)} notícias")
        
        for i, article in enumerate(articles[:3], 1):
            print(f"\n{i}. [{article['source']}] {article['title'][:60]}...")
            print(f"   🔗 {article['url'][:50]}...")
        
        # Teste 2: Com palavras-chave
        print("\n📰 Teste 2: Com palavras-chave 'dividendos'")
        articles = await get_priority_rss_news(['dividendos'])
        print(f"✅ Encontradas: {len(articles)} notícias")
        
        for i, article in enumerate(articles[:3], 1):
            print(f"\n{i}. [{article['source']}] {article['title'][:60]}...")
    
    # Executar teste
    asyncio.run(test_rss())