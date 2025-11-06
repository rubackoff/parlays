# 🚀 Arbitrage Hub - Арбитражный Хаб

## 📊 Статус проекта: ✅ **АКТИВНОЕ РАЗВИТИЕ**

**Последнее обновление:** 2025-11-06  
**Общая готовность:** 75%  
**Модули:** Крипто-биржи (32) + Prediction Markets (2)

---

## 🎯 Описание проекта

**Arbitrage Hub** - комплексная платформа для поиска арбитражных возможностей на **криптовалютных биржах** и **рынках предсказаний** (Prediction Markets).

### 🎲 Что нового:
- **Prediction Markets Arbitrage** - поиск арбитража между Polymarket и Opinion.trade
- **ML сопоставление событий** - автоматическое нахождение похожих событий (>70% сходства)
- **Анализ ордербуков** - детальный расчет прибыльности

## ✨ Основные возможности

### 💱 Крипто-биржи:
- 🔄 **Автоматический парсинг** funding rates с 32 бирж
- 📊 **Спот-перп арбитраж** - поиск возможностей между спот и фьючерсными рынками
- 📈 **Исторические данные** - графики и аналитика
- 🌐 **API + Скрапинг** - максимальный охват бирж

### 🎲 Prediction Markets:
- 🤖 **ML модель** для сопоставления событий между платформами
- 💰 **Автоматический поиск арбитража** по ордербукам
- 📊 **Фильтры и статистика** - по ROI, категориям, проценту совпадения
- 🎯 **Реальное время** - мониторинг новых возможностей

---

## 🏗️ Архитектура проекта

### **Модули:**

#### 1. **Крипто-биржи (32 биржи)** 💱
```
✅ API биржи (29): Binance, Bybit, Hyperliquid, Gate.IO, OKX, и др.
✅ Скраперы (3): EdgeX, Paradex, Pacifica
📊 Рабочих: 15/32 (47%)
⏳ В разработке: 7 новых бирж (Aster, ApeX, GRVT, GTE, Ranger, Variational, Dango)
```

#### 2. **Prediction Markets (2 платформы)** 🎲
```
✅ Polymarket Parser - события, коэффициенты, ордербуки
✅ Opinion.trade Parser - события, коэффициенты, ордербуки  
✅ Event Matcher - ML модель сопоставления (>70% сходства)
✅ Arbitrage Finder - поиск арбитража по ордербукам
⏳ Тестирование с реальными API
```

#### 3. **Бэкенд** ⚙️
```
✅ Python (FastAPI/Flask)
✅ PostgreSQL/SQLite
✅ CCXT для бирж
✅ Sentence-Transformers для ML
⏳ API endpoints для Prediction Markets
```

---

## 🚀 Быстрый старт

### **1. Установка зависимостей**
```bash
pip install -r requirements.txt
pip install sentence-transformers  # Для ML модели (опционально)
```

### **2. Настройка окружения**
```bash
# Скопируйте env_example.txt в .env и заполните
cp env_example.txt .env

# Заполните ваши данные
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

### **3. Запуск парсеров**

#### Крипто-биржи:
```bash
# Тест всех бирж
python tests/test_exchanges_direct.py

# Основной парсер
python funding_parser.py
```

#### Prediction Markets:
```bash
# Запуск поиска арбитража
cd prediction_markets
python arbitrage_finder.py

# Тест отдельных компонентов
python polymarket_parser.py
python opinion_trade_parser.py
python event_matcher.py
```

---

## 📁 Структура проекта

```
arbitrage_hub/
├── exchanges/                    # Крипто-биржи (32)
│   ├── binance.py, bybit.py, hyperliquid.py, ...
│   ├── drift_protocol.py, ostium.py, ...
│   └── (7 новых в разработке)
│
├── scrapers/                     # Веб-скраперы (3)
│   ├── edgex_scraper.py
│   ├── paradex_scraper.py
│   └── pacifica_scraper.py
│
├── prediction_markets/          # 🎲 НОВОЕ: Prediction Markets
│   ├── polymarket_parser.py    # Парсер Polymarket
│   ├── opinion_trade_parser.py # Парсер Opinion.trade
│   ├── event_matcher.py        # ML сопоставление событий
│   ├── arbitrage_finder.py     # Поиск арбитража
│   └── README.md               # Документация модуля
│
├── tests/                       # Тесты
│   └── test_exchanges_direct.py
│
├── config.py                    # Конфигурация
├── database.py                  # База данных
├── funding_parser.py            # Основной парсер
├── requirements.txt             # Зависимости
│
└── 📄 Документация:
    ├── PROJECT_OVERVIEW.md      # Глобальный план
    ├── PROGRESS_TRACKER.md      # Трекер прогресса
    ├── EXCHANGES_LIST.md        # Список бирж
    ├── PARSING_READINESS.md     # Статус готовности
    ├── Steps.md                 # Инструкции для AI
    └── ПРАВИЛА.md               # Правила работы
```

---

## 🔧 Конфигурация

### **Включенные биржи в config.py:**

```python
EXCHANGE_CONFIGS = {
    'edgex': {
        'base_url': 'https://edgex.exchange',
        'enabled': True,
        'type': 'scraper',
        'requires_selenium': True
    },
    'extended': {
        'base_url': 'https://api.starknet.extended.exchange/api/v1',
        'enabled': True
    },
    'vest': {
        'base_url': 'https://api.vest.exchange/v1',
        'enabled': True
    },
    'backpack': {
        'base_url': 'https://api.backpack.exchange/api/v1',
        'enabled': True
    }
    # ... другие биржи
}
```

---

## 📊 Текущая производительность

| Компонент | Статус | Количество | Время выполнения |
|-----------|--------|------------|------------------|
| **Paradex** | ✅ Работает | 10 пар | ~2.1s |
| **Pacifica** | ✅ Работает | 10 пар | ~2.0s |
| **EdgeX** | ⚠️ Selenium | 0 пар | SSL Error |
| **Extended** | ✅ API готов | N/A | N/A |
| **Vest** | ✅ API готов | N/A | N/A |
| **Backpack** | ✅ API готов | N/A | N/A |
| **Общий результат** | ✅ Частично | 20 пар | ~4.1s |

---

## 🎯 Следующие шаги

### **🔥 Приоритет 1: Prediction Markets**
- [ ] Протестировать парсеры с реальными API
- [ ] Получить реальные данные - события, коэффициенты, ордербуки
- [ ] Проверить ML модель - сопоставление событий
- [ ] Найти первые арбитражи на рынке

### **⚡ Приоритет 2: Крипто-биржи**
- [ ] Исправить работоспособность неработающих бирж
- [ ] Добавить 7 новых бирж (Aster, ApeX, GRVT, GTE, Ranger, Variational, Dango)
- [ ] Настроить VPN для заблокированных бирж
- [ ] Добавить спот-перп арбитражные схемы

### **🎨 Приоритет 3: Интерфейс**
- [ ] Создать веб-интерфейс на Bolt.new
- [ ] Добавить вкладку Prediction Markets
- [ ] Интегрировать с бэкендом
- [ ] Референс: https://funk-newer-everywhere-pat.trycloudflare.com/

---

## 📋 Доступные скрипты

### **Крипто-биржи:**
- `funding_parser.py` - основной парсер всех бирж
- `tests/test_exchanges_direct.py` - тест всех 32 бирж
- `tests/test_all_26_real.py` - полный тест с реальными данными

### **Prediction Markets:**
- `prediction_markets/arbitrage_finder.py` - поиск арбитража
- `prediction_markets/polymarket_parser.py` - тест Polymarket
- `prediction_markets/opinion_trade_parser.py` - тест Opinion.trade
- `prediction_markets/event_matcher.py` - тест ML модели

### **База данных:**
- `database.py` - работа с PostgreSQL/SQLite
- `setup_database.sql` - SQL схема

---

## 🆘 Решение проблем

### **EdgeX не работает:**
```bash
# Проверьте доступность
python test_edgex_simple.py

# Установите Chrome драйвер
pip install webdriver-manager
```

### **API биржи заблокированы:**
- Настройте прокси или VPN
- Используйте альтернативные домены
- Проверьте региональные ограничения

### **Проблемы с базой данных:**
```bash
# Проверьте подключение
python -c "from database import Database; db = Database(); print('OK')"
```

---

## 📚 Документация

### **Основные файлы:**
- 📘 `PROJECT_OVERVIEW.md` - **ЧИТАТЬ ПЕРВЫМ** - глобальный план проекта
- 📊 `PROGRESS_TRACKER.md` - текущий статус и задачи
- 🏦 `EXCHANGES_LIST.md` - полный список всех 32 бирж
- ✅ `PARSING_READINESS.md` - детальный статус готовности парсеров
- 📋 `Steps.md` - инструкции для AI ассистента
- 🚨 `ПРАВИЛА.md` - правила работы (ТОЛЬКО РЕАЛЬНЫЕ ДАННЫЕ!)

### **Специализированная документация:**
- 🎲 `prediction_markets/README.md` - документация Prediction Markets модуля

---

## 🎉 Статус компонентов

### ✅ Готово к работе:
- **15/32 крипто-бирж** работают с реальными данными
- **Prediction Markets модуль** создан и готов к тестированию
- **ML модель** для сопоставления событий
- **Arbitrage Finder** для поиска возможностей
- **База данных** настроена

### ⏳ В разработке:
- Тестирование Prediction Markets с реальными API
- Добавление 7 новых бирж
- Веб-интерфейс на Bolt.new
- API endpoints для PM

### 🎯 Фокус:
**ПОЛУЧЕНИЕ ПРАВИЛЬНЫХ ДАННЫХ** - никаких фейков, только реальные данные!

---

## 🤝 Поддержка

**Референс дизайна для Prediction Markets:**  
https://funk-newer-everywhere-pat.trycloudflare.com/

**Для вопросов:** проверьте документацию в корне проекта

---

## 📄 Лицензия

MIT License - используйте свободно для любых целей.

---

**🚀 Arbitrage Hub - Ваш инструмент для арбитража на крипто и prediction markets!**
