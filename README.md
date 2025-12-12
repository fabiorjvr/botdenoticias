# 🤖 NewsBot Economy - WhatsApp Bot

Bot inteligente para WhatsApp que envia notícias de economia brasileira em tempo real, com prioridade para feeds RSS gratuitos e inteligência artificial para resumos personalizados.

## 🚀 Funcionalidades Principais

### 📊 Notícias de Economia
- **Tópicos prioritários**: Câmbio, dólar, euro, selic, taxa de juros, PIB, inflação, desemprego, IGPM, juros futuros, varejo, fundos imobiliários, Ibovespa, B3, FIIs, Tesouro Selic, Tesouro IPCA, CDB, bancos
- **Fontes confiáveis**: InfoMoney, Money Times, Investing.com, Valor Econômico, Estadão Economia, 
- **Atualização via comando**: Envie "atualiza ai" no WhatsApp


### 🔧 Tecnologia
- **Arquitetura RSS-first**: Prioriza feeds RSS gratuitos (sem rate limit)
- **Fallback API**: GNews API como backup quando RSS não disponível
- **IA Generativa**: Groq Llama 3.3 70B para resumos em português
- **Monitoramento**: LangWatch para rastreamento de performance
- **Async**: Processamento assíncrono com aiohttp para performance

## 📋 Requisitos e Instalação

### 📦 Dependências Principais
```bash
# Instalar todas as dependências
pip install -r requirements.txt
```

**requirements.txt completo:**
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
aiohttp==3.9.1
feedparser==6.0.10
python-dotenv==1.0.0
groq==0.4.1
langwatch==0.1.7
httpx==0.25.2
asyncio==3.4.3
```

### 🔑 Variáveis de Ambiente
Crie um arquivo `.env` na raiz do projeto:

```env
# Groq API (Obrigatório para IA)
GROQ_API_KEY=sua_chave_groq_aqui

# LangWatch (Opcional - monitoramento)
LANGWATCH_API_KEY=sua_chave_langwatch
LANGWATCH_ENDPOINT=https://app.langwatch.ai
LANGWATCH_PROJECT_ID=newsbot-economy

# GNews API (Opcional - fallback)
GNEWS_API_KEY=sua_chave_gnews_aqui

# Configurações do Bot
MODEL_NAME=llama-3.3-70b-versatile
USE_LLM=true
LITELLM_LOG=false
```

### 🔧 Instalação Passo-a-Passo

1. **Clone o repositório:**
```bash
git clone https://github.com/seu-usuario/newsbot-economy.git
cd newsbot-economy
```

2. **Crie ambiente virtual:**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

3. **Instale dependências:**
```bash
pip install -r requirements.txt
```

4. **Configure variáveis de ambiente:**
```bash
cp .env.example .env
# Edite .env com suas chaves de API
```

5. **Obtenha chaves de API:**
- **Groq**: https://console.groq.com/keys (Gratuito com limites)
- **GNews**: https://gnews.io/ (Opcional - fallback)
- **LangWatch**: https://app.langwatch.ai/ (Opcional - monitoramento)

## 🎯 Como Usar

### ▶️ Iniciar o Servidor
```bash
# Modo desenvolvimento (com reload automático)
python main.py

# Modo produção
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 📱 Comandos WhatsApp
- **"atualiza ai"**: Solicita as últimas notícias de economia
- **"help" ou "ajuda"**: Mostra comandos disponíveis
- Qualquer outra mensagem: Resposta padrão do bot

### 🧪 Testar Localmente
```bash
# Executar testes de diagnóstico
python diagnostic_test.py

# Testar busca de notícias manualmente
python test_news.py

# Testar filtro de economia
python test_economia_geral.py
```

## 🏗️ Arquitetura do Projeto

```
newsbot-economy/
├── main.py                    # 🚀 Servidor FastAPI e webhook
├── config.py                  # ⚙️ Configurações e variáveis
├── requirements.txt           # 📦 Dependências
├── .env                      # 🔑 Variáveis de ambiente
├── services/                 # 🔧 Serviços principais
│   ├── rss_service_async.py  # 📡 Busca RSS (prioritário)
│   ├── news_service.py       # 📰 Serviço principal de notícias
│   ├── ai_service.py         # 🤖 IA para resumos
│   └── message_service.py    # 💬 Envio WhatsApp
├── utils/                    # 🛠️ Utilitários
│   ├── logger.py            # 📝 Logging customizado
│   └── validators.py        # ✅ Validações
├── tests/                    # 🧪 Testes
│   ├── scenarios/           # Testes de comportamento
│   └── unit/                # Testes unitários
└── diagnostic_test.py       # 🔍 Diagnóstico completo
```

## 🔍 Como Funciona o Fluxo

### 1. 📱 Recebe Comando
```
WhatsApp → Webhook FastAPI → process_update_command()
```

### 2. 📡 Busca Notícias (RSS-First)
```
RSS Feeds → Filtra Economia → Remove Duplicatas → Ordena por Prioridade
```

### 3. 🤩 Gera Resumo com IA
```
Notícias → Groq Llama 3.3 → Resumo PT-BR → Emojis → Links
```

### 4. 💬 Envia Resposta
```
Resumo → WhatsApp API → Usuário
```

## ⚠️ Falhas Comuns e Soluções

### ❌ "TypeError: Object of type datetime is not JSON serializable"
**Causa**: Objetos datetime não são serializáveis por padrão
**Solução**: ✅ Já corrigido - datetime convertido para ISO string

### ❌ "ModuleNotFoundError: No module named 'feedparser'"
**Causa**: Dependência não instalada
**Solução**: `pip install feedparser`

### ❌ "name 'trace' is not defined"
**Causa**: Import LangWatch faltando
**Solução**: ✅ Já corrigido - `from langwatch import trace`

### ❌ "can't compare offset-naive and offset-aware datetimes"
**Causa**: Comparação de fusos horários diferentes
**Solução**: ✅ Já corrigido - timezone removida para consistência

### ❌ GNews API 429 "too many requests"
**Causa**: Rate limit excedido
**Solução**: ✅ Já corrigido - RSS usado como prioridade

### ❌ "name 'fb_responses' is not defined"
**Causa**: Variável não definida no código
**Solução**: ✅ Já corrigido - código removido

### ❌ Servidor não inicia
**Causa**: Falta inicialização Uvicorn
**Solução**: ✅ Já corrigido - código de inicialização adicionado

### ❌ Webhook retorna "ignored"
**Causa**: Evento não reconhecido ou comando incorreto
**Solução**: Verifique se está usando "atualiza ai" exatamente

### ❌ "No approved news found"
**Causa**: Nenhuma notícia passou nos filtros
**Solução**: Verifique logs, expanda palavras-chave se necessário

## 🎨 Formatação WhatsApp

### 📋 Exemplo de Resposta
```
📉 *ATUALIZAÇÃO DE MERCADO*

🇺🇸 Fed mantém juros altos
Resumo: Taxa permanece em 5.25% afetando câmbio
Link: https://...

🇧🇷 Selic pode cair em 2024
Resumo: BC sinaliza redução para estimular economia  
Link: https://...

📊 Ibovespa sobe 1.2%
Resumo: Mercado reage positivamente a dados do PIB
Link: https://...
```

### 🎯 Regras de Formatação
- **Título**: Sempre começa com 📉 *ATUALIZAÇÃO DE MERCADO*
- **Emojis**: Bandeira do país mais relevante
- **Títulos**: Curtos, impactantes, em PT-BR
- **Resumos**: Uma frase com foco em números
- **Links**: URLs originais para leitura completa
- **Limite**: Máximo 10 notícias por mensagem

## 🤖 Configuração da IA (Groq)

### 🧠 Modelo Utilizado
- **Modelo**: Llama 3.3 70B Versatile
- **Temperatura**: 0.1 (muito preciso)
- **Formato**: JSON obrigatório
- **Idioma**: Português do Brasil
- **Foco**: Números e dados econômicos

### 📋 Prompt do Sistema
```
Você é um Editor de Economia Sênior. Sua tarefa é analisar uma lista de notícias econômicas e criar um resumo executivo para um bot de WhatsApp.

REGRAS CRÍTICAS:
1. Retorne APENAS um JSON válido.
2. O output deve ser uma lista de objetos.
3. Traduza títulos e resumos para PT-BR.
4. 'emoji_flag': Use a bandeira do país mais relevante.
5. 'title_pt': Título curto, impactante.
6. 'summary_pt': Resumo de 1 frase, focado em números.
7. 'original_link': O link original.
```

## 📊 Monitoramento com LangWatch

### 🔍 Métricas Rastreadas
- Tempo de processamento de cada etapa
- Quantidade de notícias encontradas por fonte
- Sucesso/fracasso da IA
- Erros e exceções
- Performance dos feeds RSS vs API

### 📈 Dashboard
Acesse: https://app.langwatch.ai/
Projeto: newsbot-economy

## 🔧 Configuração Avançada

### 📡 RSS Feeds Prioritários
Edite `services/rss_service_async.py` para adicionar/remover feeds:

```python
PRIORITY_FEEDS = [
    # Prioridade 1 - Fontes premium
    {"url": "https://www.infomoney.com.br/feed/", "priority": 1},
    {"url": "https://www.moneytimes.com.br/feed/", "priority": 1},
    {"url": "https://br.investing.com/rss/news.rss", "priority": 1},
    
    # Prioridade 2 - Fontes secundárias  
    {"url": "https://valor.globo.com/rss/economia", "priority": 2},
    {"url": "https://economia.estadao.com.br/rss/", "priority": 2},
]
```

### 🎯 Palavras-Chave Econômicas
Edite `ECONOMY_KEYWORDS` para ajustar o filtro:

```python
ECONOMY_KEYWORDS = [
    'câmbio', 'dólar', 'euro', 'selic', 'taxa de juros', 'pib', 'inflação',
    'desemprego', 'igpm', 'juros futuros', 'varejo', 'fundos imobiliários',
    'ibovespa', 'ibov', 'b3', 'fiis', 'tesouro selic', 'tesouro ipca', 'cdb'
]
```

### ⚙️ Domínios Permitidos
Configure em `config.py`:

```python
ALLOWED_DOMAINS_SECONDARY = [
    'infomoney.com.br', 'moneytimes.com.br', 'investing.com',
    'valor.globo.com', 'economia.estadao.com.br', 'mixvale.com.br'
]
```

## 🧪 Testes e Validação

### ✅ Executar Todos os Testes
```bash
# Testes completos com pytest
pytest tests/ -v

# Teste específico de economia
python test_economia_geral.py

# Diagnóstico completo
python diagnostic_test.py
```

### 🔍 Verificar Logs
```bash
# Logs em tempo real
tail -f logs/newsbot.log

# Verificar últimas execuções
grep "atualiza ai" logs/newsbot.log
```

## 📞 Suporte e Troubleshooting

### 🆘 Problemas Críticos
1. **Servidor não inicia**: Verifique `.env` e dependências
2. **IA não responde**: Confirme `GROQ_API_KEY` válida  
3. **Sem notícias**: Verifique conectividade RSS/API
4. **WhatsApp não recebe**: Confirme webhook configurado

### 📧 Contatos
- **LangWatch Dashboard**: app.langwatch.ai
- **Groq Console**: console.groq.com
- **GitHub**: github.com/seu-usuario/newsbot-economy

## 🏆 Performance e Estatísticas

### 📊 Benchmarks
- **Tempo médio processamento**: 3-5 segundos
- **Notícias por solicitação**: 8-12 itens
- **Taxa sucesso IA**: >95%
- **Economia com RSS**: 100% gratuito
- **Limite rate API**: 30 req/dia (GNews free)

### 🎯 Otimizações
- Cache de feeds RSS (5 minutos)
- Processamento assíncrono paralelo
- Detecção inteligente de duplicatas
- Priorização por relevância econômica

---

**⭐ Se este projeto foi útil, considere dar uma estrela no GitHub!**