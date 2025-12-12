import httpx
import asyncio
from config import settings
from utils.logger import logger
from database.db import is_duplicate, cleanup_old_entries
import random
from urllib.parse import urlparse
from services.rss_service_async import get_priority_rss_news, get_rss_news
from langwatch import trace

BLACKLIST = [
    "fofoca", "bbb", "polícia", "crime", "morte", "assassinato", "tragedia",
    "futebol", "novela", "celebridade", "horóscopo", "loteria", "sorteio",
    "política", "eleição", "vereador", "violência", "homicídio", "esporte",
    "celebs", "gossip"
]

ALLOWED_DOMAINS_STRICT = {
    "infomoney.com.br", "valor.globo.com", "moneytimes.com.br", "bloomberglinea.com.br",
    "cnnbrasil.com.br", "exame.com", "suno.com.br", "seudinheiro.com", "forbes.com.br",
    "braziljournal.com", "neofeed.com.br",
    "investing.com", "bloomberg.com", "reuters.com", "ft.com", "economist.com",
    "wsj.com", "cnbc.com", "econotimes.com",
    # Prioridade máxima: economia brasileira
    "br.investing.com", "economia.uol.com.br"
}

ALLOWED_DOMAINS_SECONDARY = {
    "uol.com.br", "g1.globo.com", "oglobo.globo.com", "estadao.com.br",
    "terra.com.br", "gazetadopovo.com.br", "metropoles.com",
    "mixvale.com.br", "dgabc.com.br",
    # Domínios internacionais de notícias financeiras
    "prnewswire.com", "businesswire.com", "marketwatch.com", "yahoo.com",
    "fool.com", "seekingalpha.com", "benzinga.com", "zacks.com",
    "theepochtimes.com", "staradvertiser.com", "livingstonenterprise.com",
    "saratogian.com", "pymnts.com", "insidermonkey.com", "roboticsandautomationnews.com",
    "nypost.com", "livemint.com", "manilatimes.net", "masslive.com",
    "newsmax.com", "tribunaonline.com.br", "folhape.com.br", "economictimes.indiatimes.com"
}

def _domain_ok_strict(link: str) -> bool:
    return any(d in (link or "") for d in ALLOWED_DOMAINS_STRICT)

def _domain_ok_secondary(link: str) -> bool:
    return any(d in (link or "") for d in ALLOWED_DOMAINS_SECONDARY)

@trace(name="fetch_news")
async def fetch_news():
    """Busca notícias com prioridade máxima para RSS feeds brasileiros de economia"""
    
    # PRIMEIRO: Tentar RSS feeds (gratuito, sem rate limit)
    logger.info("[RSS] Buscando feeds RSS prioritários de economia...")
    
    try:
        # Buscar com palavras-chave de economia geral
        keywords = [
            'câmbio', 'dólar', 'euro', 'selic', 'taxa de juros', 'pib', 'inflação',
            'desemprego', 'igpm', 'juros futuros', 'varejo', 'fundos imobiliários',
            'ibovespa', 'ibov', 'b3', 'fiis', 'tesouro selic', 'tesouro ipca',
            'cdb', 'economia', 'mercado financeiro', 'bolsa de valores', 'ações',
            'banco central', 'bc', 'política monetária', 'crédito', 'juros',
            'bacen', 'petrobras', 'bbdc4', 'itau', 'santander', 'petra4'
        ]
        rss_news = await get_priority_rss_news(keywords=keywords, max_results=15)
        
        if rss_news:
            logger.info(f"[RSS] Sucesso! {len(rss_news)} notícias dos feeds RSS")
            
            # Limpar duplicatas e aplicar filtros
            unique_news = []
            for item in rss_news:
                link = item.get("link", "")
                title = item.get("title", "")
                
                # Verificar blacklist
                if any(word in title.lower() for word in BLACKLIST):
                    logger.debug(f"[RSS] Rejeitado (blacklist): {title[:60]}...")
                    continue
                
                # Verificar duplicata
                if await is_duplicate(link):
                    logger.debug(f"[RSS] Rejeitado (duplicado): {title[:60]}...")
                    continue
                
                # Adicionar origem
                item["origin_country"] = "priority_br"
                unique_news.append(item)
            
            if unique_news:
                logger.info(f"[RSS] {len(unique_news)} notícias únicas dos feeds")
                return unique_news[:10]  # Garantir 10 notícias
        
        # Se RSS prioritário tiver poucas notícias, buscar todos os RSS
        logger.info("[RSS] Buscando todos os feeds RSS...")
        all_rss_news = await get_rss_news(keywords=keywords, max_results=20)
        
        if all_rss_news:
            unique_news = []
            for item in all_rss_news:
                link = item.get("link", "")
                title = item.get("title", "")
                
                if any(word in title.lower() for word in BLACKLIST):
                    continue
                if await is_duplicate(link):
                    continue
                
                item["origin_country"] = "rss_br"
                unique_news.append(item)
            
            if len(unique_news) >= 5:
                logger.info(f"[RSS] {len(unique_news)} notícias de todos os feeds")
                return unique_news[:10]
                
    except Exception as e:
        logger.error(f"[RSS] Erro ao buscar RSS: {e}")
    
    # Fallback: APIs tradicionais (apenas se RSS falhar completamente)
    logger.info("[API] RSS insuficiente, usando APIs como fallback...")
    
    # GNews implementation with targeted queries to maximize relevant yield
    url = "https://gnews.io/api/v4/search"
    
    # Build site filters
    br_domains = {d for d in ALLOWED_DOMAINS_STRICT if (".br" in d) or ("valor" in d) or ("money" in d) or ("suno" in d) or ("exame" in d) or ("linea" in d) or ("cnnbrasil" in d) or ("seudinheiro" in d)}
    global_domains = [d for d in ALLOWED_DOMAINS_STRICT if d not in br_domains]
    br_sites = " OR ".join([f"site:{d}" for d in sorted(br_domains)])
    global_sites = " OR ".join([f"site:{d}" for d in global_domains])
    
    logger.info("[API] Fetching news from GNews.io (Targeted)...")
    
    raw_news = []
    
    try:
        await cleanup_old_entries(24)
        async with httpx.AsyncClient() as client:
            tasks = []
            
            # 0. Prioridade máxima: InfoMoney, Money Times, Investing.com Brasil
            params_priority = {
                "apikey": settings.GNEWS_API_KEY,
                "q": "(dividendos OR economia) AND (site:infomoney.com.br OR site:moneytimes.com.br)",
                "lang": "pt",
                "max": 8,
                "sortby": "publishedAt"
            }
            tasks.append(client.get(url, params=params_priority, timeout=12.0))
            
            # 1. Brasil Economy (High priority)
            TERMS_BR = "(economia OR mercado OR financeiro)"
            TERMS_EN = "(economy OR markets OR finance)"
            params_br = {
                "apikey": settings.GNEWS_API_KEY,
                "q": TERMS_BR,
                "lang": "pt",
                "country": "br",
                "max": 5,
                "sortby": "publishedAt"
            }
            tasks.append(client.get(url, params=params_br, timeout=12.0))
            
            # 2. Global/US Economy
            params_us = {
                "apikey": settings.GNEWS_API_KEY,
                "q": TERMS_EN,
                "lang": "en",
                "country": "us",
                "max": 3,
                "sortby": "publishedAt"
            }
            tasks.append(client.get(url, params=params_us, timeout=12.0))
            
            # 3. China Economy (via Global sources)
            params_cn = {
                "apikey": settings.GNEWS_API_KEY,
                "q": "(China economy OR China markets)",
                "lang": "en",
                "max": 3,
                "sortby": "publishedAt"
            }
            tasks.append(client.get(url, params=params_cn, timeout=12.0))

            # no site-specific batch to avoid rate limits

            responses = []
            for req in tasks:
                try:
                    resp = await req
                    responses.append(resp)
                    await asyncio.sleep(0.6)
                except Exception as e:
                    responses.append(e)
            
            for i, response in enumerate(responses):
                if isinstance(response, Exception):
                    logger.error(f"[API] GNews error task {i}: {response}")
                    continue
                
                if response.status_code == 200:
                    data = response.json()
                    articles = data.get("articles", [])
                    # Tag origin for tasks; for site tasks, infer by domain
                    tag = None
                    if i == 0:
                        tag = "priority_br"  # InfoMoney, Money Times, etc.
                    elif i == 1:
                        tag = "br"
                    elif i == 2:
                        tag = "us"
                    elif i == 3:
                        tag = "cn"
                    for a in articles:
                        link = a.get("url", "")
                        if tag:
                            a["origin_country"] = tag
                        else:
                            a["origin_country"] = "br" if any(x in link for x in [".br", "globo.com", "bloomberglinea.com.br"]) else "us"
                    raw_news.extend(articles)
                else:
                    logger.warning(f"[API] GNews failed task {i}: {response.status_code} - {response.text}")

            logger.info(f"[API] Found {len(raw_news)} raw news items.")
            
            filtered_news = []
            for item in raw_news:
                title = item.get("title", "").lower()
                description = item.get("description", "")
                if description is None: description = ""
                description = description.lower()
                
                # GNews returns 'url' and 'publishedAt'
                link = item.get("url")
                
                # 1. Blacklist Filter
                if any(bad_word in title or bad_word in description for bad_word in BLACKLIST):
                    logger.warning(f"[FILTER] REJEITADO (Blacklist): {item.get('title')}")
                    continue

                # 2. Domain Reputation (Strict Whitelist)
                # Check if link contains any of the allowed domains
                # We use 'in' because GNews urls might be 'https://www.bloomberg.com/news/...'
                domain_match = _domain_ok_strict(link)
                
                if not domain_match:
                    logger.warning(f"[FILTER] REJEITADO (Domínio fora da lista): {link}")
                    continue

                # 3. Deduplication
                if await is_duplicate(link):
                    logger.warning(f"[FILTER] REJEITADO (Duplicado): {item.get('title')}")
                    continue
                    
                filtered_news.append({
                    "title": item.get("title"),
                    "description": item.get("description"),
                    "link": link,
                    "source_id": item.get("source", {}).get("name"),
                    "pubDate": item.get("publishedAt"),
                    "emoji_flag": "🇧🇷" if item.get("origin_country") == "br" else ("🇺🇸" if item.get("origin_country") == "us" else "🇨🇳")
                })
                
            # Sort by date descending
            filtered_news.sort(key=lambda x: x.get("pubDate", ""), reverse=True)
            
            # Fallback: if less than 10, try NewsData.io then pivot investing.com
            if len(filtered_news) < 10:
                logger.warning(f"[FALLBACK] Only {len(filtered_news)} approved items. Broadening queries...")
                # 1) NewsData.io fallback
                nd_url = "https://newsdata.io/api/1/news"
                nd_params = {
                    "apikey": settings.NEWSDATA_API_KEY,
                    "category": "business",
                    "language": "pt,en",
                    "country": "br,us,cn",
                    "q": "economia OR mercado OR financeiro OR economy OR markets OR finance"
                }
                try:
                    nd_resp = await client.get(nd_url, params=nd_params, timeout=12.0)
                    logger.info(f"[NewsData] Status: {nd_resp.status_code}, Response: {nd_resp.text[:200]}...")
                    if nd_resp.status_code == 200:
                        nd_data = nd_resp.json()
                        nd_items = nd_data.get("results", [])
                        logger.info(f"[NewsData] Found {len(nd_items)} items in results.")
                        added_nd = 0
                        seen = {item["link"] for item in filtered_news}
                        for it in nd_items:
                            link = it.get("link")
                            if not link or link in seen:
                                logger.warning(f"[NewsData] REJEITADO (Link vazio ou duplicado): {link}")
                                continue
                            title = (it.get("title") or "").lower()
                            desc = (it.get("description") or "").lower()
                            if any(b in title or b in desc for b in BLACKLIST):
                                logger.warning(f"[NewsData] REJEITADO (Blacklist): {title}")
                                continue
                            if not (_domain_ok_strict(link) or _domain_ok_secondary(link)):
                                logger.warning(f"[NewsData] REJEITADO (Domínio fora da lista): {link}")
                                continue
                            filtered_news.append({
                                "title": it.get("title"),
                                "description": it.get("description"),
                                "link": link,
                                "source_id": it.get("source_id"),
                                "pubDate": it.get("pubDate"),
                                "emoji_flag": "🇧🇷" if ".br" in (link or "") else "🌍"
                            })
                            seen.add(link)
                            added_nd += 1
                            if len(filtered_news) >= 10:
                                break
                        logger.info(f"[FALLBACK:NewsData] Added {added_nd} items.")
                except Exception as e:
                    logger.warning(f"[FALLBACK:NewsData] Error: {e}")

                # 2) Investing.com focused
                if len(filtered_news) < 10:
                    inv_params = {
                        "apikey": settings.GNEWS_API_KEY,
                        "q": "(economy OR markets OR finance) AND site:investing.com",
                        "lang": "en",
                        "max": 10,
                        "sortby": "publishedAt"
                    }
                    try:
                        inv_resp = await client.get(url, params=inv_params, timeout=12.0)
                        if inv_resp.status_code == 200:
                            data = inv_resp.json()
                            arts = data.get("articles", [])
                            seen = {item["link"] for item in filtered_news}
                            for a in arts:
                                link = a.get("url")
                                if not link or link in seen:
                                    continue
                                title = (a.get("title") or "").lower()
                                desc = (a.get("description") or "").lower()
                                if any(b in title or b in desc for b in BLACKLIST):
                                    continue
                                if not (_domain_ok_strict(link) or _domain_ok_secondary(link)):
                                    continue
                                filtered_news.append({
                                    "title": a.get("title"),
                                    "description": a.get("description"),
                                    "link": link,
                                    "source_id": a.get("source", {}).get("name"),
                                    "pubDate": a.get("publishedAt"),
                                    "emoji_flag": "🌍"
                                })
                                seen.add(link)
                                if len(filtered_news) >= 10:
                                    break
                    except Exception as e:
                        logger.warning(f"[FALLBACK:Investing] Error: {e}")

                filtered_news.sort(key=lambda x: x.get("pubDate", ""), reverse=True)
            logger.info(f"[FILTER] {len(filtered_news)} news items passed filters.")
            return filtered_news[:10]
    except Exception as e:
        logger.error(f"[API] Error fetching news: {e}")
        return []
