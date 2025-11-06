import os
from dotenv import load_dotenv

load_dotenv()

# Supabase configuration
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

# Database table names
CURRENT_TICKER_TABLE = 'current_ticker'
FUNDING_HISTORY_TABLE = 'funding_history'
FUNDING_AGGREGATES_TABLE = 'funding_aggregates'
EXCHANGE_STATUS_TABLE = 'exchange_status'

# Parsing configuration
PARSING_INTERVAL = 15  # minutes
BATCH_SIZE = 100
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = 'funding_parser.log'
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 3
RETRY_DELAY = 5

# Exchange configurations - 22 биржи
EXCHANGE_CONFIGS = {
    # API биржи (требуют прокси/VPN)
    'binance': {
        'base_url': 'https://fapi.binance.com',
        'api_version': 'v1',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'high'
    },
    'bybit': {
        'base_url': 'https://api.bybit.com',
        'api_version': 'v5',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'high'
    },
    'hyperliquid': {
        'base_url': 'https://api.hyperliquid.xyz',
        'enabled': True,
        'type': 'api',
        'requires_proxy': False,
        'priority': 'medium'
    },
    'gateio': {
        'base_url': 'https://api.gateio.ws/api/v4',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'mexc': {
        'base_url': 'https://contract.mexc.com/api/v1/contract',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'bingx': {
        'base_url': 'https://open-api.bingx.com',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'bitget': {
        'base_url': 'https://api.bitget.com/api/v2/mix',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'cryptocom': {
        'base_url': 'https://api.crypto.com/exchange/v1',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'kucoin': {
        'base_url': 'https://api-futures.kucoin.com',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'okx': {
        'base_url': 'https://www.okx.com',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'high'
    },
    'phemex': {
        'base_url': 'https://api.phemex.com',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'woofipro': {
        'base_url': 'https://api.woo.org',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'drift_protocol': {
        'base_url': 'https://app.drift.trade',
        'enabled': True,
        'type': 'api',
        'requires_proxy': False,
        'priority': 'medium'
    },
    'extended': {
        'base_url': 'https://api.starknet.extended.exchange',
        'enabled': True,
        'type': 'api',
        'requires_proxy': False,
        'priority': 'high'
    },
    'vest': {
        'base_url': 'https://api.vest.exchange/v1',
        'enabled': True,
        'type': 'api',
        'requires_proxy': False,
        'priority': 'high'
    },
    'backpack': {
        'base_url': 'https://api.backpack.exchange/api/v1',
        'enabled': True,
        'type': 'api',
        'requires_proxy': False,
        'priority': 'high'
    },
    'vertex_protocol': {
        'base_url': 'https://api.vertex.fi',
        'enabled': True,
        'type': 'api',
        'requires_proxy': False,
        'priority': 'medium'
    },
    'ostium': {
        'base_url': 'https://ostium.com',
        'enabled': True,
        'type': 'api',  # Теперь используем SDK вместо скрапинга
        'requires_selenium': False,
        'requires_proxy': False,
        'priority': 'medium'
    },
    'hibachi': {
        'base_url': 'https://api.hibachi.fi',
        'enabled': True,
        'type': 'api',
        'requires_proxy': False,
        'priority': 'medium'
    },
    'lighter': {
        'base_url': 'https://api.lighter.xyz',
        'enabled': True,
        'type': 'api',
        'requires_proxy': False,
        'priority': 'medium'
    },
    'woofi': {
        'base_url': 'https://api.woo.org',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    'huobi': {
        'base_url': 'https://api.hbdm.com',
        'enabled': True,
        'type': 'api',
        'requires_proxy': True,
        'priority': 'medium'
    },
    
    # Скрапер биржи (работают без прокси)
    'edgex': {
        'base_url': 'https://edgex.exchange',
        'enabled': True,
        'type': 'scraper',
        'requires_selenium': True,
        'requires_proxy': False,
        'priority': 'high'
    },
    'paradex': {
        'base_url': 'https://app.paradex.trade',
        'enabled': True,
        'type': 'scraper',
        'requires_selenium': True,
        'requires_proxy': False,
        'priority': 'high'
    },
    'pacifica': {
        'base_url': 'https://pacifica.fi',
        'enabled': True,
        'type': 'scraper',
        'requires_selenium': True,
        'requires_proxy': False,
        'priority': 'high'
    }
}

# Proxy configuration (для заблокированных бирж)
PROXY_CONFIG = {
    'enabled': False,  # Включить при необходимости
    'http': os.getenv('HTTP_PROXY'),
    'https': os.getenv('HTTPS_PROXY'),
    'username': os.getenv('PROXY_USERNAME'),
    'password': os.getenv('PROXY_PASSWORD')
}

# Retry configuration
RETRY_CONFIG = {
    'max_retries': 3,
    'retry_delay': 5,  # seconds
    'backoff_factor': 2
}

# Data aggregation periods
AGGREGATION_PERIODS = ['1h', '3h', '6h', '12h', '1d', '3d', '7d']

# Exchange priorities for parsing order
EXCHANGE_PRIORITIES = {
    'high': 1,
    'medium': 2,
    'low': 3
}

# Funding rate validation
FUNDING_RATE_LIMITS = {
    'min_rate': -0.75,  # -75%
    'max_rate': 0.75,   # +75%
    'max_change_per_15min': 0.1  # 10% change per 15 minutes
}
