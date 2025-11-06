# 🔗 ПОЛЕЗНЫЕ ССЫЛКИ И ДАННЫЕ

## 📊 КРИПТОВАЛЮТНЫЕ БИРЖИ (DEX/CEX)

### ✅ Уже проверенные:
1. **Binance** - https://binance-docs.github.io/apidocs/futures/en/
2. **Bybit** - https://bybit-exchange.github.io/docs/v5/intro
3. **Gate.IO** - https://www.gate.io/docs/developers/apiv4/
4. **Hyperliquid** - https://hyperliquid.gitbook.io/hyperliquid-docs/
5. **Drift Protocol** - https://docs.drift.trade/

### 🆕 Новые биржи для добавления:

#### **ApeX Protocol**
- **Документация:** https://api-docs.omni.apex.exchange/#introduction
- **GitBook:** https://apex-pro.gitbook.io/apex-pro
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **Aster**
- **Документация:** https://docs.asterdex.com/
- **API Key:** `43f81dc17023ac7f01de161e255dc739858366813eae148db7b3619c38d7aa32`
- **API Secret:** `6e4794cddb8184d35f594ebd08dd6051e4a05560a82277c8353a652654722fb3`
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **Avantis**
- **SDK:** https://sdk.avantisfi.com/api_reference.html
- **Документация:** https://docs.avantisfi.com/avantis-sdk/avantis-sdk
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **GMX**
- **API REST v2:** https://docs.gmx.io/docs/api/rest-v2
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **GRVT**
- **API Docs:** https://api-docs.grvt.io/
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **Reya**
- **API:** https://app.reya.xyz/api-page
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **MYX Finance**
- **GitBook:** https://myxfinance.gitbook.io/myx/protocol/api
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **dYdX**
- **Документация:** https://docs.dydx.xyz/
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **Extended**
- **Документация:** https://docs.extended.exchange/
- **API Key:** `244acc49dd2570552ec97a12d62632ce`
- **Stark Key Public:** `0x49efc63363691d904ef039e2d0788ac029f8a201a162b3631c2240be560ceb5`
- **Stark Key Private:** `0x4ccc01f9e3617cdc4777abaa329bc66395825e8e6268fb40210b50375982c55`
- **Vault Number:** `226252`
- **Client ID:** `125326`
- **Тип:** DEX (StarkNet)
- **Статус:** Требует интеграции

#### **Vest**
- **API Docs:** https://docs.vestmarkets.com/vest-api
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **Backpack**
- **Спецификация:** `openapi.txt` (в папке проекта)
- **Тип:** CEX
- **Статус:** Требует интеграции

#### **Lighter**
- **API Docs:** https://apidocs.lighter.xyz/docs/get-started-for-programmers-1#/
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **Hibachi**
- **Python SDK:** https://pypi.org/project/hibachi-xyz/
- **API Docs:** https://api-doc.hibachi.xyz/
- **Тип:** DEX
- **Статус:** Требует интеграции

#### **Paradex**
- **API General:** https://docs.paradex.trade/api/general-information
- **WebSocket:** https://docs.paradex.trade/ws/general-information
- **Тип:** DEX (StarkNet)
- **Статус:** Скрапер существует

#### **EdgeX**
- **Документация:** https://edgex-1.gitbook.io/edgeX-documentation/api
- **Authentication:** https://edgex-1.gitbook.io/edgeX-documentation/api/authentication#auth-header
- **WebSocket API:** https://edgex-1.gitbook.io/edgeX-documentation/api/websocket-api
- **Тип:** DEX
- **Статус:** Скрапер существует

---

## 🎲 PREDICTION MARKETS (ПРИОРИТЕТ!)

### **Polymarket** 🔥
- **PolyRouter API:** https://docs.polyrouter.io/
  - Больше рынков
  - Ограничение: 10 запросов в минуту
  - **API Key:** `pk_285b2c42ac35dd4ab19d046034dbd5b01e56a4855a3ec323b84e1e861859f805`
- **Официальная документация:** https://docs.polymarket.com/quickstart/introduction/main?dub_id=YGRcAFNRHWlDry78
- **Статус:** ✅ Парсер создан, требует тестирования

### **Opinion.trade** 🔥
- **API Models:** https://docs.opinion.trade/developer-guide/api-references/models
- **API Methods:** https://docs.opinion.trade/developer-guide/api-references/methods
- **Статус:** ✅ Парсер создан, требует тестирования

---

## ❌ БИРЖИ УДАЛЕННЫЕ ИЗ СПИСКА

### **Pacifica**
- **Причина:** Работает только по приглашению
- **Статус:** Удалена из списка

### **WooFi**
- **Причина:** Низкий приоритет
- **Статус:** Удалена из списка

---

## 📝 ЗАМЕТКИ

### Типы аутентификации:
- **API Keys** - Aster, Extended, Polymarket
- **Stark Keys** - Extended, Paradex (StarkNet based)
- **OAuth/JWT** - EdgeX
- **No Auth** - Большинство публичных API

### Приоритеты тестирования:
1. **🔥 ВЫСОКИЙ:** Polymarket, Opinion.trade (Prediction Markets)
2. **⚡ СРЕДНИЙ:** ApeX, GMX, dYdX, GRVT, Lighter (популярные DEX)
3. **📊 НИЗКИЙ:** Остальные DEX
4. **⏸️ ОТЛОЖЕНО:** CEX биржи

### Технические особенности:
- **StarkNet DEXs:** Extended, Paradex - требуют специальных библиотек
- **SDK Required:** Avantis, Hibachi - имеют готовые SDK
- **WebSocket Support:** EdgeX, Paradex, dYdX
- **REST Only:** Большинство остальных

---

## 🔐 API КЛЮЧИ И КРЕДЫ

### Хранение:
- Все API ключи должны быть в `.env` файле
- **НИКОГДА** не коммитить ключи в git
- Использовать `env_example.txt` как шаблон

### Формат в .env:
```bash
# Aster
ASTER_API_KEY=43f81dc17023ac7f01de161e255dc739858366813eae148db7b3619c38d7aa32
ASTER_API_SECRET=6e4794cddb8184d35f594ebd08dd6051e4a05560a82277c8353a652654722fb3

# Extended
EXTENDED_API_KEY=244acc49dd2570552ec97a12d62632ce
EXTENDED_STARK_PUBLIC=0x49efc63363691d904ef039e2d0788ac029f8a201a162b3631c2240be560ceb5
EXTENDED_STARK_PRIVATE=0x4ccc01f9e3617cdc4777abaa329bc66395825e8e6268fb40210b50375982c55
EXTENDED_VAULT=226252
EXTENDED_CLIENT_ID=125326

# Polymarket
POLYMARKET_API_KEY=pk_285b2c42ac35dd4ab19d046034dbd5b01e56a4855a3ec323b84e1e861859f805
```

---

## 📚 РЕФЕРЕНС ПРОЕКТЫ

1. **Prediction Markets Arbitrage:** https://funk-newer-everywhere-pat.trycloudflare.com/
2. **BasisTrade.xyz** - дизайн референс для CEX
3. **FutFlows.com** - дизайн референс для фандинг рейтов

---

*Последнее обновление: 2025-11-06*
*Всего бирж: 40+ (32 крипто + 2 PM + новые)*

