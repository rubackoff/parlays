import time
import logging
import schedule
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import traceback
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import (
    EXCHANGE_CONFIGS, PARSING_INTERVAL, LOG_LEVEL, LOG_FORMAT, LOG_FILE,
    EXCHANGE_PRIORITIES, AGGREGATION_PERIODS, FUNDING_RATE_LIMITS
)
from database import DatabaseManager

# Import all exchange classes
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
from exchanges.extended import Extended
from exchanges.vest import Vest
from exchanges.vertex_protocol import VertexProtocol
from exchanges.backpack import Backpack
from exchanges.ostium import Ostium
from exchanges.hibachi import Hibachi
from exchanges.woofi import WooFi

# Import scrapers
from scrapers.edgex_scraper import EdgeXScraper
from scrapers.paradex_scraper import ParadeXScraper
from scrapers.pacifica_scraper import PacificaScraper

class FundingParser:
    """Main funding rate parser for all 22 exchanges"""
    
    def __init__(self, use_database=True, max_workers=5):
        self.logger = logging.getLogger('funding_parser')
        self.use_database = use_database
        self.max_workers = max_workers
        
        if use_database:
            self.db = DatabaseManager()
        else:
            self.db = None
            self.logger.info("Running without database - data will not be saved")
        
        self.exchanges = {}
        self.scrapers = {}
        self._initialize_exchanges()
        self._setup_logging()
        
        # Statistics
        self.stats = {
            'total_parses': 0,
            'successful_parses': 0,
            'failed_parses': 0,
            'last_parse_time': None,
            'start_time': datetime.now()
        }
    
    def _setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=getattr(logging, LOG_LEVEL),
            format=LOG_FORMAT,
            handlers=[
                logging.FileHandler(LOG_FILE),
                logging.StreamHandler()
            ]
        )
    
    def _initialize_exchanges(self):
        """Initialize exchange instances with priority ordering"""
        exchange_classes = {
            'binance': Binance,
            'bybit': Bybit,
            'hyperliquid': Hyperliquid,
            'gateio': GateIO,
            'mexc': MEXC,
            'bingx': BingX,
            'bitget': Bitget,
            'cryptocom': Cryptocom,
            'kucoin': KuCoin,
            'okx': OKX,
            'phemex': Phemex,
            'woofipro': WooFiPro,
            'drift_protocol': DriftProtocol,
            'extended': Extended,
            'vest': Vest,
            'vertex_protocol': VertexProtocol,
            'backpack': Backpack,
            'ostium': Ostium,
            'hibachi': Hibachi,
            'woofi': WooFi
        }
        
        scraper_classes = {
            'edgex': EdgeXScraper,
            'paradex': ParadeXScraper,
            'pacifica': PacificaScraper
        }
        
        # Sort exchanges by priority
        sorted_exchanges = sorted(
            EXCHANGE_CONFIGS.items(),
            key=lambda x: EXCHANGE_PRIORITIES.get(x[1].get('priority', 'medium'), 3)
        )
        
        for exchange_name, config in sorted_exchanges:
            if not config.get('enabled', False):
                self.logger.info(f"Skipping {exchange_name} (disabled)")
                continue
            
            try:
                if config.get('type') == 'scraper':
                    # Initialize scraper
                    if exchange_name in scraper_classes:
                        scraper_class = scraper_classes[exchange_name]
                        self.scrapers[exchange_name] = scraper_class(config)
                        self.logger.info(f"Initialized {exchange_name} scraper")
                    else:
                        self.logger.warning(f"No scraper implementation found for {exchange_name}")
                else:
                    # Initialize API exchange
                    if exchange_name in exchange_classes:
                        exchange_class = exchange_classes[exchange_name]
                        self.exchanges[exchange_name] = exchange_class(config)
                        self.logger.info(f"Initialized {exchange_name} exchange")
                    else:
                        self.logger.warning(f"No API implementation found for {exchange_name}")
                        
            except Exception as e:
                self.logger.error(f"Failed to initialize {exchange_name}: {e}")
                if self.db:
                    self.db.update_exchange_status(exchange_name, False, str(e))
    
    def parse_exchange(self, exchange_name: str) -> Dict[str, Any]:
        """Parse funding rates for a specific exchange"""
        try:
            if exchange_name in self.exchanges:
                # API exchange
                exchange = self.exchanges[exchange_name]
                result = exchange.get_funding_rates()
                
                if result and result.get('success'):
                    if self.db:
                        self.db.update_exchange_status(exchange_name, True)
                    return {
                        'venue': exchange_name,
                        'success': True,
                        'data': result.get('data', []),
                        'timestamp': int(time.time() * 1000)
                    }
                else:
                    error_msg = result.get('error', 'Unknown error') if result else 'No response'
                    if self.db:
                        self.db.update_exchange_status(exchange_name, False, error_msg)
                    return {
                        'venue': exchange_name,
                        'success': False,
                        'error': error_msg,
                        'timestamp': int(time.time() * 1000)
                    }
                    
            elif exchange_name in self.scrapers:
                # Scraper exchange
                scraper = self.scrapers[exchange_name]
                result = scraper.scrape_funding_rates()
                
                if result and result.get('success'):
                    if self.db:
                        self.db.update_exchange_status(exchange_name, True)
                    return {
                        'venue': exchange_name,
                        'success': True,
                        'data': result.get('data', []),
                        'timestamp': int(time.time() * 1000)
                    }
                else:
                    error_msg = result.get('error', 'Unknown error') if result else 'No response'
                    if self.db:
                        self.db.update_exchange_status(exchange_name, False, error_msg)
                    return {
                        'venue': exchange_name,
                        'success': False,
                        'error': error_msg,
                        'timestamp': int(time.time() * 1000)
                    }
            else:
                return {
                    'venue': exchange_name,
                    'success': False,
                    'error': 'Exchange not found',
                    'timestamp': int(time.time() * 1000)
                }
                
        except Exception as e:
            error_msg = f"Exception in {exchange_name}: {str(e)}"
            self.logger.error(error_msg)
            if self.db:
                self.db.update_exchange_status(exchange_name, False, error_msg)
            return {
                'venue': exchange_name,
                'success': False,
                'error': error_msg,
                'timestamp': int(time.time() * 1000)
            }
    
    def parse_all_exchanges(self) -> Dict[str, Any]:
        """Parse all exchanges in parallel"""
        start_time = time.time()
        self.logger.info("Starting parsing of all exchanges...")
        
        all_exchanges = list(self.exchanges.keys()) + list(self.scrapers.keys())
        results = {}
        
        # Parse exchanges in parallel
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_exchange = {
                executor.submit(self.parse_exchange, exchange_name): exchange_name 
                for exchange_name in all_exchanges
            }
            
            for future in as_completed(future_to_exchange):
                exchange_name = future_to_exchange[future]
                try:
                    result = future.result()
                    results[exchange_name] = result
                    
                    if result['success']:
                        self.logger.info(f"✅ {exchange_name}: Successfully parsed {len(result.get('data', []))} pairs")
                    else:
                        self.logger.warning(f"❌ {exchange_name}: {result.get('error', 'Unknown error')}")
                        
                except Exception as e:
                    self.logger.error(f"❌ {exchange_name}: Exception: {e}")
                    results[exchange_name] = {
                        'venue': exchange_name,
                        'success': False,
                        'error': f'Exception: {str(e)}',
                        'timestamp': int(time.time() * 1000)
                    }
        
        # Process results and save to database
        self._process_parsing_results(results)
        
        # Update statistics
        self.stats['total_parses'] += 1
        self.stats['successful_parses'] += sum(1 for r in results.values() if r['success'])
        self.stats['failed_parses'] += sum(1 for r in results.values() if not r['success'])
        self.stats['last_parse_time'] = datetime.now()
        
        execution_time = time.time() - start_time
        self.logger.info(f"Parsing completed in {execution_time:.2f}s. "
                        f"Success: {self.stats['successful_parses']}, "
                        f"Failed: {self.stats['failed_parses']}")
        
        return results
    
    def _process_parsing_results(self, results: Dict[str, Any]):
        """Process parsing results and save to database"""
        if not self.db:
            return
        
        try:
            # Save current data
            current_data = []
            historical_data = []
            
            for exchange_name, result in results.items():
                if result['success'] and result.get('data'):
                    for pair_data in result['data']:
                        # Standardize data format
                        standardized_data = self._standardize_data(exchange_name, pair_data)
                        
                        if standardized_data:
                            current_data.append(standardized_data)
                            
                            # Add to historical data if funding rate changed
                            if self._should_add_to_history(standardized_data):
                                historical_data.append(standardized_data)
            
            # Save to database
            if current_data:
                for data in current_data:
                    self.db.insert_current_data(data)
                self.logger.info(f"Saved {len(current_data)} current records to database")
            
            if historical_data:
                self.db.insert_historical_data(historical_data)
                self.logger.info(f"Saved {len(historical_data)} historical records to database")
            
            # Calculate aggregates
            self.db.calculate_aggregates()
            
        except Exception as e:
            self.logger.error(f"Error processing parsing results: {e}")
    
    def _standardize_data(self, venue: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Standardize data format for database storage"""
        try:
            # Extract and validate funding rate
            funding_rate = data.get('funding_rate', 0.0)
            if not isinstance(funding_rate, (int, float)):
                funding_rate = 0.0
            
            # Validate funding rate limits
            if funding_rate < FUNDING_RATE_LIMITS['min_rate'] or funding_rate > FUNDING_RATE_LIMITS['max_rate']:
                self.logger.warning(f"Invalid funding rate for {venue}:{data.get('market', 'unknown')}: {funding_rate}")
                return None
            
            return {
                'venue': venue,
                'market': data.get('market', 'unknown'),
                'last_price': data.get('last_price', 0.0),
                'volume_24h': data.get('volume_24h', 0.0),
                'current_funding_rate': funding_rate,
                'predicted_funding_rate': data.get('predicted_funding_rate'),
                'next_funding_time': data.get('next_funding_time'),
                'timestamp': int(time.time() * 1000),
                'exchange_specific': data
            }
        except Exception as e:
            self.logger.error(f"Error standardizing data for {venue}: {e}")
            return None
    
    def _should_add_to_history(self, data: Dict[str, Any]) -> bool:
        """Determine if data should be added to historical records"""
        # Add to history if funding rate changed significantly
        # This is a simple implementation - you might want to compare with previous values
        return True
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get parsing statistics"""
        stats = self.stats.copy()
        
        if self.db:
            db_stats = self.db.get_database_stats()
            stats.update(db_stats)
        
        # Calculate success rate
        if stats['total_parses'] > 0:
            stats['success_rate'] = (stats['successful_parses'] / stats['total_parses']) * 100
        else:
            stats['success_rate'] = 0.0
        
        # Calculate uptime
        if stats['start_time']:
            uptime = datetime.now() - stats['start_time']
            stats['uptime'] = str(uptime).split('.')[0]  # Remove microseconds
        
        return stats
    
    def start_scheduled_parsing(self):
        """Start scheduled parsing every 15 minutes"""
        self.logger.info(f"Starting scheduled parsing every {PARSING_INTERVAL} minutes")
        
        # Schedule parsing
        schedule.every(PARSING_INTERVAL).minutes.do(self.parse_all_exchanges)
        
        # Initial parse
        self.parse_all_exchanges()
        
        # Keep running
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except KeyboardInterrupt:
                self.logger.info("Stopping scheduled parsing...")
                break
            except Exception as e:
                self.logger.error(f"Error in scheduled parsing: {e}")
                time.sleep(60)  # Wait before retrying
    
    def cleanup_old_data(self, days_to_keep: int = 365):
        """Clean up old data from database"""
        if self.db:
            deleted_count = self.db.cleanup_old_data(days_to_keep)
            self.logger.info(f"Cleaned up {deleted_count} old records")
            return deleted_count
        return 0
    
    def refresh_database_views(self):
        """Refresh database materialized views"""
        if self.db:
            success = self.db.refresh_materialized_views()
            if success:
                self.logger.info("Database views refreshed successfully")
            else:
                self.logger.error("Failed to refresh database views")
            return success
        return False

def main():
    """Main function"""
    parser = FundingParser(use_database=False)  # Работаем без БД
    
    # Убираем проверку базы данных
    # if parser.db and not parser.db.test_connection():
    #     parser.logger.error("Database connection failed. Exiting.")
    #     return
    
    # Start scheduled parsing
    parser.start_scheduled_parsing()

if __name__ == "__main__":
    main()
