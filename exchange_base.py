import requests
import time
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import json
import ssl
import urllib3
from config import REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY

# Отключаем SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Прокси настройки (обновлено)
PROXY_URL = "http://user115323:y8f2ca@194.87.169.198:3093"
PROXIES = {
    'http': PROXY_URL,
    'https': PROXY_URL
}

class ExchangeBase(ABC):
    """Base class for all exchange implementations"""
    
    def __init__(self, name: str, base_url: str, config: Dict[str, Any]):
        self.name = name
        self.base_url = base_url
        self.config = config
        self.session = requests.Session()
        self.session.timeout = REQUEST_TIMEOUT
        # Всегда используем прокси для всех бирж
        self.session.proxies.update(PROXIES)
        self.logger = logging.getLogger(f"exchange.{name.lower()}")
        
        # Set default headers
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def _make_request(self, method: str, url: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Make HTTP request with retry logic and aggressive timeout"""
        # Установим агрессивный таймаут для предотвращения зависаний
        kwargs.setdefault('timeout', 15)  # Увеличили для прокси
        
        # Добавляем SSL bypass для Huobi
        if 'hbdm.com' in url:
            kwargs.setdefault('verify', False)
        
        for attempt in range(MAX_RETRIES):
            try:
                self.logger.debug(f"Making {method} request to {url} (attempt {attempt + 1})")
                response = self.session.request(method, url, **kwargs)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.Timeout as e:
                self.logger.warning(f"Request timeout (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(1)  # Короткая задержка между попытками
                else:
                    self.logger.error(f"Request timed out after {MAX_RETRIES} attempts")
                    return None
            except requests.exceptions.ConnectionError as e:
                self.logger.warning(f"Connection error (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(1)
                else:
                    self.logger.error(f"Connection failed after {MAX_RETRIES} attempts")
                    return None
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Request failed (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(1)
                else:
                    self.logger.error(f"Request failed after {MAX_RETRIES} attempts: {e}")
                    return None
            except json.JSONDecodeError as e:
                self.logger.error(f"Failed to parse JSON response: {e}")
                return None
            except Exception as e:
                self.logger.error(f"Unexpected error during request: {e}")
                return None
    
    def _get(self, url: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Make GET request"""
        return self._make_request('GET', url, **kwargs)
    
    def _post(self, url: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Make POST request"""
        return self._make_request('POST', url, **kwargs)
    
    @abstractmethod
    def get_perp_symbols(self) -> List[str]:
        """Get list of perpetual trading pairs"""
        pass
    
    @abstractmethod
    def get_current_funding_and_ticker(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get current funding rate and ticker data for a symbol"""
        pass
    
    @abstractmethod
    def get_historical_funding(self, symbol: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get historical funding rates for a symbol"""
        pass
    
    def standardize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Standardize data format across all exchanges"""
        timestamp = int(time.time() * 1000)
        
        return {
            'venue': self.name,
            'market': data.get('market', ''),
            'last_price': float(data.get('last_price', 0)),
            'volume_24h': float(data.get('volume_24h', 0)),
            'current_funding_rate': float(data.get('current_funding_rate', 0)),
            'predicted_funding_rate': float(data.get('predicted_funding_rate', 0)) if data.get('predicted_funding_rate') is not None else None,
            'next_funding_time': data.get('next_funding_time', 0),
            'timestamp': timestamp,
            'exchange_specific': data.get('exchange_specific', {})
        }
    
    def standardize_historical_data(self, data_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Standardize historical funding data format"""
        standardized = []
        for data in data_list:
            standardized.append({
                'venue': self.name,
                'market': data.get('market', ''),
                'funding_time': data.get('funding_time', 0),
                'funding_rate': float(data.get('funding_rate', 0)),
                'timestamp': int(time.time() * 1000)
            })
        return standardized
    
    def get_funding_periods(self, symbol: str) -> Dict[str, float]:
        """Calculate funding rates for different time periods"""
        try:
            historical_data = self.get_historical_funding(symbol, limit=1000)
            if not historical_data:
                return {}
            
            now = int(time.time() * 1000)
            periods = {
                '8h': 8 * 60 * 60 * 1000,
                '16h': 16 * 60 * 60 * 1000,
                '1d': 24 * 60 * 60 * 1000,
                '3d': 3 * 24 * 60 * 60 * 1000,
                '7d': 7 * 24 * 60 * 60 * 1000,
                '14d': 14 * 24 * 60 * 60 * 1000,
                '30d': 30 * 24 * 60 * 60 * 1000,
                '180d': 180 * 24 * 60 * 60 * 1000,
                '365d': 365 * 24 * 60 * 60 * 1000
            }
            
            result = {}
            for period_name, period_ms in periods.items():
                try:
                    cutoff_time = now - period_ms
                    period_data = [d for d in historical_data if d.get('funding_time', 0) >= cutoff_time]
                    if period_data:
                        avg_rate = sum(d.get('funding_rate', 0) for d in period_data) / len(period_data)
                        result[period_name] = avg_rate
                    else:
                        result[period_name] = 0.0
                except Exception as e:
                    self.logger.warning(f"Error calculating period {period_name} for {symbol}: {e}")
                    result[period_name] = 0.0
            
            return result
        except Exception as e:
            self.logger.error(f"Error calculating funding periods for {symbol}: {e}")
            return {}
    
    def health_check(self) -> bool:
        """Check if exchange API is accessible"""
        try:
            symbols = self.get_perp_symbols()
            return len(symbols) > 0
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False
