-- Create tables for funding rate parser

-- Current ticker data table
CREATE TABLE IF NOT EXISTS current_ticker (
    id BIGSERIAL PRIMARY KEY,
    venue VARCHAR(100) NOT NULL,
    market VARCHAR(100) NOT NULL,
    last_price DECIMAL(20, 8) NOT NULL,
    volume_24h DECIMAL(20, 8) NOT NULL,
    current_funding_rate DECIMAL(10, 6) NOT NULL,
    predicted_funding_rate DECIMAL(10, 6),
    next_funding_time BIGINT,
    timestamp BIGINT NOT NULL,
    exchange_specific JSONB DEFAULT '{}',
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Unique constraint on venue and market
    UNIQUE(venue, market)
);

-- Historical funding data table
CREATE TABLE IF NOT EXISTS funding_history (
    id BIGSERIAL PRIMARY KEY,
    venue VARCHAR(100) NOT NULL,
    market VARCHAR(100) NOT NULL,
    funding_time BIGINT NOT NULL,
    funding_rate DECIMAL(10, 6) NOT NULL,
    timestamp BIGINT NOT NULL,
    exchange_specific JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Unique constraint on venue, market, and funding_time
    UNIQUE(venue, market, funding_time)
);

-- Aggregated historical data for quick access
CREATE TABLE IF NOT EXISTS funding_aggregates (
    id BIGSERIAL PRIMARY KEY,
    venue VARCHAR(100) NOT NULL,
    market VARCHAR(100) NOT NULL,
    period VARCHAR(20) NOT NULL, -- '1h', '3h', '6h', '12h', '1d', '3d', '7d'
    avg_funding_rate DECIMAL(10, 6) NOT NULL,
    min_funding_rate DECIMAL(10, 6) NOT NULL,
    max_funding_rate DECIMAL(10, 6) NOT NULL,
    count_samples INTEGER NOT NULL,
    period_start BIGINT NOT NULL,
    period_end BIGINT NOT NULL,
    calculated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Unique constraint on venue, market, and period
    UNIQUE(venue, market, period)
);

-- Exchange status tracking
CREATE TABLE IF NOT EXISTS exchange_status (
    id BIGSERIAL PRIMARY KEY,
    venue VARCHAR(100) NOT NULL,
    last_successful_parse TIMESTAMP WITH TIME ZONE,
    last_error TEXT,
    error_count INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(venue)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_current_ticker_venue ON current_ticker(venue);
CREATE INDEX IF NOT EXISTS idx_current_ticker_market ON current_ticker(market);
CREATE INDEX IF NOT EXISTS idx_current_ticker_timestamp ON current_ticker(timestamp);

CREATE INDEX IF NOT EXISTS idx_funding_history_venue ON funding_history(venue);
CREATE INDEX IF NOT EXISTS idx_funding_history_market ON funding_history(market);
CREATE INDEX IF NOT EXISTS idx_funding_history_funding_time ON funding_history(funding_time);
CREATE INDEX IF NOT EXISTS idx_funding_history_timestamp ON funding_history(timestamp);

CREATE INDEX IF NOT EXISTS idx_funding_aggregates_venue ON funding_aggregates(venue);
CREATE INDEX IF NOT EXISTS idx_funding_aggregates_market ON funding_aggregates(market);
CREATE INDEX IF NOT EXISTS idx_funding_aggregates_period ON funding_aggregates(period);
CREATE INDEX IF NOT EXISTS idx_funding_aggregates_period_end ON funding_aggregates(period_end);

CREATE INDEX IF NOT EXISTS idx_exchange_status_venue ON exchange_status(venue);
CREATE INDEX IF NOT EXISTS idx_exchange_status_is_active ON exchange_status(is_active);

-- Create a view for easy access to funding periods
CREATE OR REPLACE VIEW funding_periods AS
SELECT 
    ct.venue,
    ct.market,
    ct.last_price,
    ct.volume_24h,
    ct.current_funding_rate,
    ct.predicted_funding_rate,
    ct.next_funding_time,
    
    -- Get aggregated data from funding_aggregates table
    fa_1h.avg_funding_rate as funding_1h,
    fa_3h.avg_funding_rate as funding_3h,
    fa_6h.avg_funding_rate as funding_6h,
    fa_12h.avg_funding_rate as funding_12h,
    fa_1d.avg_funding_rate as funding_1d,
    fa_3d.avg_funding_rate as funding_3d,
    fa_7d.avg_funding_rate as funding_7d,
    
    -- Additional metrics
    fa_1d.min_funding_rate as funding_1d_min,
    fa_1d.max_funding_rate as funding_1d_max,
    fa_3d.min_funding_rate as funding_3d_min,
    fa_3d.max_funding_rate as funding_3d_max,
    fa_7d.min_funding_rate as funding_7d_min,
    fa_7d.max_funding_rate as funding_7d_max
    
FROM current_ticker ct
LEFT JOIN funding_aggregates fa_1h ON ct.venue = fa_1h.venue AND ct.market = fa_1h.market AND fa_1h.period = '1h'
LEFT JOIN funding_aggregates fa_3h ON ct.venue = fa_3h.venue AND ct.market = fa_3h.market AND fa_3h.period = '3h'
LEFT JOIN funding_aggregates fa_6h ON ct.venue = fa_6h.venue AND ct.market = fa_6h.market AND fa_6h.period = '6h'
LEFT JOIN funding_aggregates fa_12h ON ct.venue = fa_12h.venue AND ct.market = fa_12h.market AND fa_12h.period = '12h'
LEFT JOIN funding_aggregates fa_1d ON ct.venue = fa_1d.venue AND ct.market = fa_1d.market AND fa_1d.period = '1d'
LEFT JOIN funding_aggregates fa_3d ON ct.venue = fa_3d.venue AND ct.market = fa_3d.market AND fa_3d.period = '3d'
LEFT JOIN funding_aggregates fa_7d ON ct.venue = fa_7d.venue AND ct.market = fa_7d.market AND fa_7d.period = '7d';

-- Create a function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_current_ticker_updated_at 
    BEFORE UPDATE ON current_ticker 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Function to calculate and store aggregates
CREATE OR REPLACE FUNCTION calculate_funding_aggregates()
RETURNS INTEGER AS $$
DECLARE
    record_count INTEGER := 0;
    current_time BIGINT;
BEGIN
    -- Get current timestamp in milliseconds
    current_time := EXTRACT(EPOCH FROM NOW()) * 1000;
    
    -- Calculate 1 hour aggregates
    INSERT INTO funding_aggregates (venue, market, period, avg_funding_rate, min_funding_rate, max_funding_rate, count_samples, period_start, period_end)
    SELECT 
        venue,
        market,
        '1h' as period,
        AVG(funding_rate) as avg_funding_rate,
        MIN(funding_rate) as min_funding_rate,
        MAX(funding_rate) as max_funding_rate,
        COUNT(*) as count_samples,
        current_time - (60 * 60 * 1000) as period_start,
        current_time as period_end
    FROM funding_history
    WHERE funding_time >= current_time - (60 * 60 * 1000)
    GROUP BY venue, market
    ON CONFLICT (venue, market, period) 
    DO UPDATE SET
        avg_funding_rate = EXCLUDED.avg_funding_rate,
        min_funding_rate = EXCLUDED.min_funding_rate,
        max_funding_rate = EXCLUDED.max_funding_rate,
        count_samples = EXCLUDED.count_samples,
        period_start = EXCLUDED.period_start,
        period_end = EXCLUDED.period_end,
        calculated_at = NOW();
    
    GET DIAGNOSTICS record_count = ROW_COUNT;
    
    -- Calculate 3 hour aggregates
    INSERT INTO funding_aggregates (venue, market, period, avg_funding_rate, min_funding_rate, max_funding_rate, count_samples, period_start, period_end)
    SELECT 
        venue,
        market,
        '3h' as period,
        AVG(funding_rate) as avg_funding_rate,
        MIN(funding_rate) as min_funding_rate,
        MAX(funding_rate) as max_funding_rate,
        COUNT(*) as count_samples,
        current_time - (3 * 60 * 60 * 1000) as period_start,
        current_time as period_end
    FROM funding_history
    WHERE funding_time >= current_time - (3 * 60 * 60 * 1000)
    GROUP BY venue, market
    ON CONFLICT (venue, market, period) 
    DO UPDATE SET
        avg_funding_rate = EXCLUDED.avg_funding_rate,
        min_funding_rate = EXCLUDED.min_funding_rate,
        max_funding_rate = EXCLUDED.max_funding_rate,
        count_samples = EXCLUDED.count_samples,
        period_start = EXCLUDED.period_start,
        period_end = EXCLUDED.period_end,
        calculated_at = NOW();
    
    -- Calculate 6 hour aggregates
    INSERT INTO funding_aggregates (venue, market, period, avg_funding_rate, min_funding_rate, max_funding_rate, count_samples, period_start, period_end)
    SELECT 
        venue,
        market,
        '6h' as period,
        AVG(funding_rate) as avg_funding_rate,
        MIN(funding_rate) as min_funding_rate,
        MAX(funding_rate) as max_funding_rate,
        COUNT(*) as count_samples,
        current_time - (6 * 60 * 60 * 1000) as period_start,
        current_time as period_end
    FROM funding_history
    WHERE funding_time >= current_time - (6 * 60 * 60 * 1000)
    GROUP BY venue, market
    ON CONFLICT (venue, market, period) 
    DO UPDATE SET
        avg_funding_rate = EXCLUDED.avg_funding_rate,
        min_funding_rate = EXCLUDED.min_funding_rate,
        max_funding_rate = EXCLUDED.max_funding_rate,
        count_samples = EXCLUDED.count_samples,
        period_start = EXCLUDED.period_start,
        period_end = EXCLUDED.period_end,
        calculated_at = NOW();
    
    -- Calculate 12 hour aggregates
    INSERT INTO funding_aggregates (venue, market, period, avg_funding_rate, min_funding_rate, max_funding_rate, count_samples, period_start, period_end)
    SELECT 
        venue,
        market,
        '12h' as period,
        AVG(funding_rate) as avg_funding_rate,
        MIN(funding_rate) as min_funding_rate,
        MAX(funding_rate) as max_funding_rate,
        COUNT(*) as count_samples,
        current_time - (12 * 60 * 60 * 1000) as period_start,
        current_time as period_end
    FROM funding_history
    WHERE funding_time >= current_time - (12 * 60 * 60 * 1000)
    GROUP BY venue, market
    ON CONFLICT (venue, market, period) 
    DO UPDATE SET
        avg_funding_rate = EXCLUDED.avg_funding_rate,
        min_funding_rate = EXCLUDED.min_funding_rate,
        max_funding_rate = EXCLUDED.max_funding_rate,
        count_samples = EXCLUDED.count_samples,
        period_start = EXCLUDED.period_start,
        period_end = EXCLUDED.period_end,
        calculated_at = NOW();
    
    -- Calculate 1 day aggregates
    INSERT INTO funding_aggregates (venue, market, period, avg_funding_rate, min_funding_rate, max_funding_rate, count_samples, period_start, period_end)
    SELECT 
        venue,
        market,
        '1d' as period,
        AVG(funding_rate) as avg_funding_rate,
        MIN(funding_rate) as min_funding_rate,
        MAX(funding_rate) as max_funding_rate,
        COUNT(*) as count_samples,
        current_time - (24 * 60 * 60 * 1000) as period_start,
        current_time as period_end
    FROM funding_history
    WHERE funding_time >= current_time - (24 * 60 * 60 * 1000)
    GROUP BY venue, market
    ON CONFLICT (venue, market, period) 
    DO UPDATE SET
        avg_funding_rate = EXCLUDED.avg_funding_rate,
        min_funding_rate = EXCLUDED.min_funding_rate,
        max_funding_rate = EXCLUDED.max_funding_rate,
        count_samples = EXCLUDED.count_samples,
        period_start = EXCLUDED.period_start,
        period_end = EXCLUDED.period_end,
        calculated_at = NOW();
    
    -- Calculate 3 day aggregates
    INSERT INTO funding_aggregates (venue, market, period, avg_funding_rate, min_funding_rate, max_funding_rate, count_samples, period_start, period_end)
    SELECT 
        venue,
        market,
        '3d' as period,
        AVG(funding_rate) as avg_funding_rate,
        MIN(funding_rate) as min_funding_rate,
        MAX(funding_rate) as max_funding_rate,
        COUNT(*) as count_samples,
        current_time - (3 * 24 * 60 * 60 * 1000) as period_start,
        current_time as period_end
    FROM funding_history
    WHERE funding_time >= current_time - (3 * 24 * 60 * 60 * 1000)
    GROUP BY venue, market
    ON CONFLICT (venue, market, period) 
    DO UPDATE SET
        avg_funding_rate = EXCLUDED.avg_funding_rate,
        min_funding_rate = EXCLUDED.min_funding_rate,
        max_funding_rate = EXCLUDED.max_funding_rate,
        count_samples = EXCLUDED.count_samples,
        period_start = EXCLUDED.period_start,
        period_end = EXCLUDED.period_end,
        calculated_at = NOW();
    
    -- Calculate 7 day aggregates
    INSERT INTO funding_aggregates (venue, market, period, avg_funding_rate, min_funding_rate, max_funding_rate, count_samples, period_start, period_end)
    SELECT 
        venue,
        market,
        '7d' as period,
        AVG(funding_rate) as avg_funding_rate,
        MIN(funding_rate) as min_funding_rate,
        MAX(funding_rate) as max_funding_rate,
        COUNT(*) as count_samples,
        current_time - (7 * 24 * 60 * 60 * 1000) as period_start,
        current_time as period_end
    FROM funding_history
    WHERE funding_time >= current_time - (7 * 24 * 60 * 60 * 1000)
    GROUP BY venue, market
    ON CONFLICT (venue, market, period) 
    DO UPDATE SET
        avg_funding_rate = EXCLUDED.avg_funding_rate,
        min_funding_rate = EXCLUDED.min_funding_rate,
        max_funding_rate = EXCLUDED.max_funding_rate,
        count_samples = EXCLUDED.count_samples,
        period_start = EXCLUDED.period_start,
        period_end = EXCLUDED.period_end,
        calculated_at = NOW();
    
    RETURN record_count;
END;
$$ LANGUAGE plpgsql;

-- Create a function to clean up old data
CREATE OR REPLACE FUNCTION cleanup_old_funding_data(days_to_keep INTEGER DEFAULT 365)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM funding_history 
    WHERE funding_time < EXTRACT(EPOCH FROM NOW() - INTERVAL '1 day' * days_to_keep) * 1000;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    -- Also clean up old aggregates
    DELETE FROM funding_aggregates 
    WHERE period_end < EXTRACT(EPOCH FROM NOW() - INTERVAL '1 day' * days_to_keep) * 1000;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Function to refresh aggregates periodically
CREATE OR REPLACE FUNCTION refresh_funding_aggregates()
RETURNS VOID AS $$
BEGIN
    PERFORM calculate_funding_aggregates();
END;
$$ LANGUAGE plpgsql;

-- Grant necessary permissions (adjust as needed for your Supabase setup)
-- GRANT ALL ON ALL TABLES IN SCHEMA public TO authenticated;
-- GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO authenticated;

-- Create a materialized view for better performance on complex queries
CREATE MATERIALIZED VIEW IF NOT EXISTS funding_summary AS
SELECT 
    ct.venue,
    ct.market,
    ct.last_price,
    ct.volume_24h,
    ct.current_funding_rate,
    ct.predicted_funding_rate,
    ct.next_funding_time,
    COUNT(fh.id) as historical_records_count,
    MIN(fh.funding_time) as first_funding_time,
    MAX(fh.funding_time) as last_funding_time,
    es.is_active as exchange_active,
    es.last_successful_parse,
    es.error_count
FROM current_ticker ct
LEFT JOIN funding_history fh ON ct.venue = fh.venue AND ct.market = fh.market
LEFT JOIN exchange_status es ON ct.venue = es.venue
GROUP BY ct.venue, ct.market, ct.last_price, ct.volume_24h, ct.current_funding_rate, ct.predicted_funding_rate, ct.next_funding_time, es.is_active, es.last_successful_parse, es.error_count;

-- Create index on materialized view
CREATE INDEX IF NOT EXISTS idx_funding_summary_venue ON funding_summary(venue);
CREATE INDEX IF NOT EXISTS idx_funding_summary_market ON funding_summary(market);

-- Function to refresh materialized view
CREATE OR REPLACE FUNCTION refresh_funding_summary()
RETURNS VOID AS $$
BEGIN
    REFRESH MATERIALIZED VIEW funding_summary;
END;
$$ LANGUAGE plpgsql;
