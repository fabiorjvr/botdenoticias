import json
from groq import AsyncGroq
from config import settings
from utils.logger import logger

# Strict JSON Schema Definition (Groq uses 'json_schema' in response_format)
# Note: Groq's JSON mode is robust, but we'll provide the schema in the system prompt 
# and use response_format={"type": "json_object"} to ensure valid JSON.
# Llama 3.3 70B is very good at following schemas in prompts.

SYSTEM_PROMPT = """
Você é um Editor de Economia Sênior. Sua tarefa é analisar uma lista de notícias econômicas e criar um resumo executivo para um bot de WhatsApp.

REGRAS CRÍTICAS:
1. Retorne APENAS um JSON válido.
2. O output deve ser uma lista de objetos.
3. Traduza títulos e resumos para PT-BR.
4. 'emoji_flag': Use a bandeira do país mais relevante.
5. 'title_pt': Título curto, impactante.
6. 'summary_pt': Resumo de 1 frase, focado em números.
7. 'original_link': O link original.

SCHEMA ESPERADO:
{
  "news": [
    {
      "emoji_flag": "🇺🇸",
      "title_pt": "Título em PT",
      "summary_pt": "Resumo em PT",
      "original_link": "https://..."
    }
  ]
}
"""

async def generate_summary(news_list):
    if not news_list:
        return []

    client = AsyncGroq(api_key=settings.GROQ_API_KEY)
    
    logger.info("[LLM] Sending payload to Groq (Llama 3.3 70B)...")
    
    # Converter objetos datetime para strings antes de serializar
    serializable_news = []
    for news_item in news_list:
        serializable_item = {}
        for key, value in news_item.items():
            if hasattr(value, 'isoformat'):  # Verifica se é datetime
                serializable_item[key] = value.isoformat()
            else:
                serializable_item[key] = value
        serializable_news.append(serializable_item)
    
    # Prepare payload
    payload = json.dumps(serializable_news, ensure_ascii=False)
    
    try:
        completion = await client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": f"INPUT DATA:\n{payload}"
                }
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        
        text_response = completion.choices[0].message.content
        parsed_data = json.loads(text_response)
        
        # Handle potential wrapper key "news" or direct list
        if isinstance(parsed_data, dict) and "news" in parsed_data:
            items = parsed_data["news"]
        elif isinstance(parsed_data, list):
            items = parsed_data
        else:
            # Fallback: try to find a list in values
            items = []
            for key, value in parsed_data.items():
                if isinstance(value, list):
                    items = value
                    break
        
        logger.success(f"[LLM] Response received. Processed {len(items)} items.")
        return items
        
    except Exception as e:
        logger.error(f"[LLM] Error calling Groq: {e}")
        return []
