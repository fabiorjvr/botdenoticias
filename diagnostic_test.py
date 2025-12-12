"""
Diagnóstico completo do servidor
Testa cada endpoint e identifica onde está travando
"""

import requests
import json
import time
from datetime import datetime

def print_header(text):
    """Imprime cabeçalho formatado"""
    print("\n" + "="*70)
    print(f"🔍 {text}")
    print("="*70)

def test_endpoint(name, method, url, payload=None, timeout=5):
    """
    Testa um endpoint específico
    
    Returns:
        True se passou, False se falhou
    """
    print(f"\n🧪 Testando: {name}")
    print(f"   URL: {url}")
    print(f"   Method: {method}")
    
    if payload:
        print(f"   Payload: {json.dumps(payload, indent=2)}")
    
    start_time = time.time()
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=timeout)
        elif method == "POST":
            response = requests.post(url, json=payload, timeout=timeout)
        else:
            print(f"   ❌ Método {method} não suportado")
            return False
        
        elapsed = time.time() - start_time
        
        print(f"   ✅ Status: {response.status_code}")
        print(f"   ⏱️  Tempo: {elapsed:.2f}s")
        print(f"   📦 Response: {response.text[:200]}")
        
        return True
        
    except requests.Timeout:
        elapsed = time.time() - start_time
        print(f"   ⏱️  TIMEOUT após {elapsed:.2f}s")
        print(f"   🚨 SERVIDOR TRAVOU - não respondeu em {timeout}s")
        return False
        
    except requests.ConnectionError as e:
        print(f"   🔌 ERRO DE CONEXÃO: {e}")
        print(f"   🚨 Servidor não está rodando ou não acessível")
        return False
        
    except Exception as e:
        print(f"   ❌ ERRO: {type(e).__name__}: {e}")
        return False

def main():
    """Executa bateria de testes"""
    
    print_header("DIAGNÓSTICO DO SERVIDOR - INÍCIO")
    print(f"⏰ Horário: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    base_url = "http://localhost:8000"
    results = []
    
    # ==================================================
    # TESTE 1: Endpoint raiz
    # ==================================================
    print_header("TESTE 1: Endpoint Raiz (GET /)")
    
    result = test_endpoint(
        name="Root endpoint",
        method="GET",
        url=f"{base_url}/",
        timeout=5
    )
    results.append(("Root endpoint", result))
    
    if not result:
        print("\n🚨 FALHA CRÍTICA: Endpoint raiz não responde")
        print("💡 Possíveis causas:")
        print("   1. Servidor não está rodando")
        print("   2. Porta incorreta (verifique se é 8000)")
        print("   3. Servidor travado em inicialização")
        print("\n🔧 Ação: Reinicie o servidor com:")
        print("   taskkill /F /IM python.exe")
        print("   python main.py")
        return
    
    # ==================================================
    # TESTE 2: Health check
    # ==================================================
    print_header("TESTE 2: Health Check (GET /health)")
    
    result = test_endpoint(
        name="Health check",
        method="GET",
        url=f"{base_url}/health",
        timeout=5
    )
    results.append(("Health check", result))
    
    # ==================================================
    # TESTE 3: Webhook vazio
    # ==================================================
    print_header("TESTE 3: Webhook Vazio (POST /webhook)")
    
    result = test_endpoint(
        name="Webhook vazio",
        method="POST",
        url=f"{base_url}/webhook",
        payload={},
        timeout=5
    )
    results.append(("Webhook vazio", result))
    
    # ==================================================
    # TESTE 4: Webhook com evento desconhecido
    # ==================================================
    print_header("TESTE 4: Webhook Evento Desconhecido")
    
    result = test_endpoint(
        name="Webhook evento desconhecido",
        method="POST",
        url=f"{base_url}/webhook",
        payload={
            "event": "unknownEvent",
            "response": {}
        },
        timeout=5
    )
    results.append(("Webhook evento desconhecido", result))
    
    # ==================================================
    # TESTE 5: Webhook onMessage simples
    # ==================================================
    print_header("TESTE 5: Webhook onMessage Simples")
    
    result = test_endpoint(
        name="Webhook onMessage simples",
        method="POST",
        url=f"{base_url}/webhook",
        payload={
            "event": "onMessage",
            "response": {
                "body": "oi",
                "from": "5511999999999@c.us"
            }
        },
        timeout=10  # Mais tempo para processar
    )
    results.append(("Webhook onMessage simples", result))
    
    if not result:
        print("\n🚨 WEBHOOK TRAVOU!")
        print("💡 Provável causa: Código travado no processamento da mensagem")
        print("🔍 Verifique:")
        print("   1. Se há chamadas síncronas (requests.get) em funções async")
        print("   2. Se aiohttp sessions estão sendo fechadas")
        print("   3. Se há loops infinitos sem await asyncio.sleep()")
        print("   4. Se há exceções não tratadas")
    
    # ==================================================
    # TESTE 6: Webhook com comando 'atualiza ai'
    # ==================================================
    print_header("TESTE 6: Webhook Comando 'atualiza ai'")
    
    result = test_endpoint(
        name="Webhook comando atualiza ai",
        method="POST",
        url=f"{base_url}/webhook",
        payload={
            "event": "onMessage",
            "response": {
                "body": "atualiza ai",
                "from": "5511999999999@c.us"
            }
        },
        timeout=30  # Comando de atualização pode demorar
    )
    results.append(("Webhook comando atualiza", result))
    
    if not result:
        print("\n🚨 COMANDO 'ATUALIZA AI' TRAVOU!")
        print("💡 Provável causa: fetch_news() está travado")
        print("🔍 Verifique:")
        print("   1. Se RSS feeds estão acessíveis")
        print("   2. Se há timeout configurado (15s recomendado)")
        print("   3. Se sessions estão sendo fechadas corretamente")
    
    # ==================================================
    # RESUMO
    # ==================================================
    print_header("RESUMO DOS TESTES")
    
    total = len(results)
    passed = sum(1 for _, result in results if result)
    failed = total - passed
    
    print(f"\n📊 Resultados:")
    print(f"   ✅ Passou: {passed}/{total}")
    print(f"   ❌ Falhou: {failed}/{total}")
    
    print("\n📋 Detalhes:")
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} - {name}")
    
    # ==================================================
    # RECOMENDAÇÕES
    # ==================================================
    print_header("RECOMENDAÇÕES")
    
    if failed == 0:
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        print("✅ Servidor está funcionando corretamente")
    
    elif results[0][1] == False:
        print("\n🚨 PROBLEMA CRÍTICO: Servidor não responde")
        print("\n🔧 Ações imediatas:")
        print("   1. Verifique se o processo está rodando:")
        print("      netstat -ano | findstr :8000")
        print("   2. Se estiver, mate e reinicie:")
        print("      taskkill /F /PID <PID>")
        print("      python main.py")
        print("   3. Verifique logs de erro no console")
    
    elif not results[-1][1]:
        print("\n🚨 PROBLEMA: Webhook trava com comando 'atualiza ai'")
        print("\n🔧 Ações sugeridas:")
        print("   1. Adicione logs em fetch_news():")
        print("      logger.info('Iniciando fetch_news')")
        print("      logger.info('Finalizando fetch_news')")
        print("   2. Adicione timeout explícito:")
        print("      rss_service = RSSService(timeout=15)")
        print("   3. Verifique se está fechando sessions:")
        print("      await rss_service.close()")
        print("   4. Use async/await corretamente:")
        print("      await session.get() # ✅")
        print("      requests.get()      # ❌")
    
    else:
        print("\n⚠️  ALGUNS TESTES FALHARAM")
        print("\n🔧 Verifique os logs acima para identificar o problema")
    
    print_header("DIAGNÓSTICO CONCLUÍDO")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Testes interrompidos pelo usuário")
    except Exception as e:
        print(f"\n\n❌ ERRO NO DIAGNÓSTICO: {e}")
        import traceback
        traceback.print_exc()