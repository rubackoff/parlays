#!/usr/bin/env python3
"""
ПОЛНОЕ ТЕСТИРОВАНИЕ ВСЕХ БИРЖ
Цель: Получить ВСЕ торговые пары и funding rates со ВСЕХ бирж БЕЗ ОШИБОК
"""

import sys
import os
import time
from datetime import datetime

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Устанавливаем переменные окружения
os.environ['RPC_URL'] = 'https://arb1.arbitrum.io/rpc'

def test_exchange(exchange_name, exchange_class, config):
    """Тестирование одной биржи"""
    print(f"\n{'='*60}")
    print(f"🔍 Тестирую: {exchange_name.upper()}")
    print(f"{'='*60}")
    
    try:
        # Инициализация биржи
        exchange = exchange_class(config)
        print(f"✅ Биржа инициализирована")
        
        # Получение funding rates
        print(f"📊 Получаю данные...")
        result = exchange.get_funding_rates()
        
        if result and result.get('success'):
            data = result.get('data', [])
            print(f"✅ УСПЕХ: Получено {len(data)} торговых пар")
            
            # Показываем первые 5 пар
            if data:
                print(f"\n📋 Примеры пар (первые 5):")
                for i, pair in enumerate(data[:5], 1):
                    market = pair.get('market', 'N/A')
                    price = pair.get('last_price', 0)
                    funding = pair.get('funding_rate', 0)
                    print(f"   {i}. {market}: ${price:,.2f} | Funding: {funding*100:+.4f}%")
            
            return {
                'exchange': exchange_name,
                'status': 'SUCCESS',
                'pairs_count': len(data),
                'data': data
            }
        else:
            error = result.get('error', 'Unknown error') if result else 'No response'
            print(f"❌ ОШИБКА: {error}")
            return {
                'exchange': exchange_name,
                'status': 'FAILED',
                'error': error,
                'pairs_count': 0
            }
            
    except Exception as e:
        print(f"❌ ИСКЛЮЧЕНИЕ: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'exchange': exchange_name,
            'status': 'EXCEPTION',
            'error': str(e),
            'pairs_count': 0
        }

def main():
    """Главная функция"""
    print("="*80)
    print("⚡ ПОЛНОЕ ТЕСТИРОВАНИЕ ВСЕХ БИРЖ - ПОЛУЧЕНИЕ ВСЕХ ТОРГОВЫХ ПАР")
    print("="*80)
    print(f"⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Цель: Получить ВСЕ пары со ВСЕХ бирж БЕЗ ОШИБОК")
    print()
    
    # Импортируем классы бирж
    from exchanges.binance import Binance
    from exchanges.bybit import Bybit
    from exchanges.hyperliquid import Hyperliquid
    from exchanges.gateio import GateIO
    from exchanges.mexc import MEXC
    from exchanges.bingx import BingX
    from exchanges.bitget import Bitget
    from exchanges.cryptocom import Cryptocom
    from exchanges.kucoin import KuCoin
    from exchanges.okx import OKX
    from exchanges.phemex import Phemex
    from exchanges.woofipro import WooFiPro
    from exchanges.drift_protocol import DriftProtocol
    from exchanges.ostium import Ostium
    from exchanges.woofi import WooFi
    from exchanges.huobi import Huobi
    
    # Конфигурации бирж
    exchanges_to_test = [
        ('binance', Binance, {'base_url': 'https://fapi.binance.com', 'enabled': True}),
        ('bybit', Bybit, {'base_url': 'https://api.bybit.com', 'enabled': True}),
        ('hyperliquid', Hyperliquid, {'base_url': 'https://api.hyperliquid.xyz', 'enabled': True}),
        ('gateio', GateIO, {'base_url': 'https://api.gateio.ws/api/v4', 'enabled': True}),
        ('mexc', MEXC, {'base_url': 'https://contract.mexc.com/api/v1/contract', 'enabled': True}),
        ('bingx', BingX, {'base_url': 'https://open-api.bingx.com', 'enabled': True}),
        ('bitget', Bitget, {'base_url': 'https://api.bitget.com/api/v2/mix', 'enabled': True}),
        ('cryptocom', Cryptocom, {'base_url': 'https://api.crypto.com/exchange/v1', 'enabled': True}),
        ('kucoin', KuCoin, {'base_url': 'https://api-futures.kucoin.com', 'enabled': True}),
        ('okx', OKX, {'base_url': 'https://www.okx.com', 'enabled': True}),
        ('phemex', Phemex, {'base_url': 'https://api.phemex.com', 'enabled': True}),
        ('woofipro', WooFiPro, {'base_url': 'https://api.woo.org', 'enabled': True}),
        ('drift_protocol', DriftProtocol, {'base_url': 'https://app.drift.trade', 'enabled': True}),
        ('ostium', Ostium, {'base_url': 'https://ostium.com', 'enabled': True}),
        ('woofi', WooFi, {'base_url': 'https://api.woo.org', 'enabled': True}),
        ('huobi', Huobi, {'base_url': 'https://api.hbdm.com', 'enabled': True}),
    ]
    
    results = []
    total_pairs = 0
    working_exchanges = 0
    
    # Тестируем каждую биржу
    for exchange_name, exchange_class, config in exchanges_to_test:
        result = test_exchange(exchange_name, exchange_class, config)
        results.append(result)
        
        if result['status'] == 'SUCCESS':
            working_exchanges += 1
            total_pairs += result['pairs_count']
        
        time.sleep(1)  # Пауза между биржами
    
    # Итоговый отчет
    print("\n" + "="*80)
    print("📊 ИТОГОВЫЙ ОТЧЕТ")
    print("="*80)
    
    print(f"\n✅ Работающие биржи ({working_exchanges}/{len(exchanges_to_test)}):")
    for result in results:
        if result['status'] == 'SUCCESS':
            print(f"   ✅ {result['exchange']}: {result['pairs_count']} пар")
    
    print(f"\n❌ Неработающие биржи ({len(exchanges_to_test) - working_exchanges}/{len(exchanges_to_test)}):")
    for result in results:
        if result['status'] != 'SUCCESS':
            error = result.get('error', 'Unknown')
            print(f"   ❌ {result['exchange']}: {error[:80]}")
    
    print(f"\n📈 СТАТИСТИКА:")
    print(f"   • Всего бирж протестировано: {len(exchanges_to_test)}")
    print(f"   • Работающих: {working_exchanges}")
    print(f"   • Неработающих: {len(exchanges_to_test) - working_exchanges}")
    print(f"   • Всего торговых пар: {total_pairs}")
    print(f"   • Процент успеха: {(working_exchanges/len(exchanges_to_test)*100):.1f}%")
    
    if working_exchanges > 0:
        print(f"\n🎉 УСПЕХ! {working_exchanges} бирж работают стабильно!")
    else:
        print(f"\n💥 ПРОВАЛ! Ни одна биржа не работает!")
    
    # Сохраняем результаты в файл
    with open('test_results.txt', 'w', encoding='utf-8') as f:
        f.write(f"Тестирование бирж - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Работающих: {working_exchanges}/{len(exchanges_to_test)}\n")
        f.write(f"Всего пар: {total_pairs}\n\n")
        
        for result in results:
            f.write(f"{result['exchange']}: {result['status']}")
            if result['status'] == 'SUCCESS':
                f.write(f" - {result['pairs_count']} пар\n")
            else:
                f.write(f" - {result.get('error', 'Unknown')}\n")
    
    print(f"\n💾 Результаты сохранены в test_results.txt")

if __name__ == "__main__":
    main()
