import logging
from typing import List, Dict, Any, Optional
from supabase import create_client, Client
from config import (
    SUPABASE_URL, SUPABASE_KEY, CURRENT_TICKER_TABLE, FUNDING_HISTORY_TABLE, 
    FUNDING_AGGREGATES_TABLE, EXCHANGE_STATUS_TABLE, BATCH_SIZE
)
import time

class DatabaseManager:
    """Manages database operations for Supabase"""
    
    def __init__(self):
        self.logger = logging.getLogger('database')
        self.client: Optional[Client] = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Supabase client"""
        try:
            if SUPABASE_URL and SUPABASE_KEY:
                self.client = create_client(SUPABASE_URL, SUPABASE_KEY)
                self.logger.info("Supabase client initialized successfully")
            else:
                self.logger.warning("Supabase credentials not found. Database operations will be skipped.")
                self.client = None
        except Exception as e:
            self.logger.error(f"Failed to initialize Supabase client: {e}")
            self.client = None
    
    def is_connected(self) -> bool:
        """Check if database is connected"""
        return self.client is not None
    
    def insert_current_data(self, data: Dict[str, Any]) -> bool:
        """Insert or update current ticker data"""
        if not self.is_connected():
            self.logger.warning("Database not connected. Skipping insert.")
            return False
        
        try:
            # Prepare data for insertion
            insert_data = {
                'venue': data['venue'],
                'market': data['market'],
                'last_price': data['last_price'],
                'volume_24h': data['volume_24h'],
                'current_funding_rate': data['current_funding_rate'],
                'predicted_funding_rate': data.get('predicted_funding_rate'),
                'next_funding_time': data.get('next_funding_time'),
                'timestamp': data['timestamp'],
                'exchange_specific': data.get('exchange_specific', {}),
                'updated_at': 'now()'
            }
            
            # Upsert data (insert or update on conflict)
            result = self.client.table(CURRENT_TICKER_TABLE).upsert(
                insert_data,
                on_conflict='venue,market'
            ).execute()
            
            self.logger.info(f"Successfully inserted/updated current data for {data['venue']}:{data['market']}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error inserting current data: {e}")
            return False
    
    def insert_historical_data(self, data_list: List[Dict[str, Any]]) -> bool:
        """Insert historical funding data"""
        if not self.is_connected():
            self.logger.warning("Database not connected. Skipping insert.")
            return False
        
        if not data_list:
            return True
        
        try:
            # Prepare data for insertion
            insert_data = []
            for data in data_list:
                insert_data.append({
                    'venue': data['venue'],
                    'market': data['market'],
                    'funding_time': data['funding_time'],
                    'funding_rate': data['funding_rate'],
                    'timestamp': data['timestamp'],
                    'exchange_specific': data.get('exchange_specific', {}),
                    'created_at': 'now()'
                })
            
            # Insert in batches to avoid payload size limits
            for i in range(0, len(insert_data), BATCH_SIZE):
                batch = insert_data[i:i + BATCH_SIZE]
                
                # Upsert historical data (insert or update on conflict)
                result = self.client.table(FUNDING_HISTORY_TABLE).upsert(
                    batch,
                    on_conflict='venue,market,funding_time'
                ).execute()
                
                self.logger.info(f"Inserted batch {i//BATCH_SIZE + 1} of historical data ({len(batch)} records)")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error inserting historical data: {e}")
            return False
    
    def update_exchange_status(self, venue: str, success: bool, error_message: str = None) -> bool:
        """Update exchange status in the database"""
        if not self.is_connected():
            return False
        
        try:
            current_time = 'now()'
            
            if success:
                # Update successful parse
                result = self.client.table(EXCHANGE_STATUS_TABLE).upsert({
                    'venue': venue,
                    'last_successful_parse': current_time,
                    'last_error': None,
                    'error_count': 0,
                    'is_active': True,
                    'updated_at': current_time
                }, on_conflict='venue').execute()
            else:
                # Update error status
                result = self.client.table(EXCHANGE_STATUS_TABLE).upsert({
                    'venue': venue,
                    'last_error': error_message,
                    'error_count': self.client.rpc('increment_error_count', {'venue_name': venue}).execute(),
                    'is_active': True,
                    'updated_at': current_time
                }, on_conflict='venue').execute()
            
            self.logger.info(f"Updated exchange status for {venue}: success={success}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating exchange status for {venue}: {e}")
            return False
    
    def get_exchange_status(self, venue: str) -> Optional[Dict[str, Any]]:
        """Get exchange status from database"""
        if not self.is_connected():
            return None
        
        try:
            result = self.client.table(EXCHANGE_STATUS_TABLE).select('*').eq('venue', venue).execute()
            if result.data:
                return result.data[0]
            return None
        except Exception as e:
            self.logger.error(f"Error getting exchange status for {venue}: {e}")
            return None
    
    def calculate_aggregates(self) -> bool:
        """Calculate and store funding rate aggregates"""
        if not self.is_connected():
            return False
        
        try:
            # Call the database function to calculate aggregates
            result = self.client.rpc('calculate_funding_aggregates').execute()
            self.logger.info("Successfully calculated funding aggregates")
            return True
        except Exception as e:
            self.logger.error(f"Error calculating aggregates: {e}")
            return False
    
    def get_funding_aggregates(self, venue: str, market: str, period: str = '1d') -> Optional[Dict[str, Any]]:
        """Get funding aggregates for a specific venue, market, and period"""
        if not self.is_connected():
            return None
        
        try:
            result = self.client.table(FUNDING_AGGREGATES_TABLE).select('*').eq('venue', venue).eq('market', market).eq('period', period).execute()
            if result.data:
                return result.data[0]
            return None
        except Exception as e:
            self.logger.error(f"Error getting funding aggregates: {e}")
            return None
    
    def get_funding_periods_view(self, venue: str = None, market: str = None) -> List[Dict[str, Any]]:
        """Get data from funding_periods view"""
        if not self.is_connected():
            return []
        
        try:
            query = self.client.table('funding_periods').select('*')
            
            if venue:
                query = query.eq('venue', venue)
            if market:
                query = query.eq('market', market)
            
            result = query.execute()
            return result.data
        except Exception as e:
            self.logger.error(f"Error getting funding periods: {e}")
            return []
    
    def cleanup_old_data(self, days_to_keep: int = 365) -> int:
        """Clean up old funding data"""
        if not self.is_connected():
            return 0
        
        try:
            result = self.client.rpc('cleanup_old_funding_data', {'days_to_keep': days_to_keep}).execute()
            deleted_count = result.data if result.data else 0
            self.logger.info(f"Cleaned up {deleted_count} old records")
            return deleted_count
        except Exception as e:
            self.logger.error(f"Error cleaning up old data: {e}")
            return 0
    
    def refresh_materialized_views(self) -> bool:
        """Refresh materialized views for better performance"""
        if not self.is_connected():
            return False
        
        try:
            # Refresh funding summary view
            self.client.rpc('refresh_funding_summary').execute()
            
            # Refresh funding aggregates
            self.client.rpc('refresh_funding_aggregates').execute()
            
            self.logger.info("Successfully refreshed materialized views")
            return True
        except Exception as e:
            self.logger.error(f"Error refreshing materialized views: {e}")
            return False
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        if not self.is_connected():
            return {}
        
        try:
            stats = {}
            
            # Count records in each table
            for table in [CURRENT_TICKER_TABLE, FUNDING_HISTORY_TABLE, FUNDING_AGGREGATES_TABLE, EXCHANGE_STATUS_TABLE]:
                result = self.client.table(table).select('id', count='exact').execute()
                stats[f'{table}_count'] = result.count if hasattr(result, 'count') else 0
            
            # Get exchange status summary
            active_exchanges = self.client.table(EXCHANGE_STATUS_TABLE).select('venue').eq('is_active', True).execute()
            stats['active_exchanges'] = len(active_exchanges.data) if active_exchanges.data else 0
            
            return stats
        except Exception as e:
            self.logger.error(f"Error getting database stats: {e}")
            return {}
    
    def test_connection(self) -> bool:
        """Test database connection"""
        if not self.is_connected():
            return False
        
        try:
            # Try to get a simple count
            result = self.client.table(CURRENT_TICKER_TABLE).select('id', count='exact').execute()
            self.logger.info("Database connection test successful")
            return True
        except Exception as e:
            self.logger.error(f"Database connection test failed: {e}")
            return False
