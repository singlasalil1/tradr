-- Options Database Schema
-- Stores option contracts, chains, and pricing data for intraday trading

-- Option Contracts Table
CREATE TABLE IF NOT EXISTS option_contracts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT UNIQUE NOT NULL,                    -- e.g., "NIFTY24DEC20000CE"
    underlying TEXT NOT NULL,                        -- e.g., "NIFTY", "BANKNIFTY"
    option_type TEXT NOT NULL CHECK(option_type IN ('CE', 'PE')),
    strike_price REAL NOT NULL,
    expiry_date TEXT NOT NULL,                       -- YYYY-MM-DD format
    exchange TEXT DEFAULT 'NSE',
    lot_size INTEGER DEFAULT 1,

    -- Market Data (updated frequently)
    last_price REAL DEFAULT 0.0,
    bid_price REAL DEFAULT 0.0,
    ask_price REAL DEFAULT 0.0,
    bid_qty INTEGER DEFAULT 0,
    ask_qty INTEGER DEFAULT 0,
    volume INTEGER DEFAULT 0,
    open_interest INTEGER DEFAULT 0,

    -- Greeks
    delta REAL DEFAULT 0.0,
    gamma REAL DEFAULT 0.0,
    theta REAL DEFAULT 0.0,
    vega REAL DEFAULT 0.0,
    rho REAL DEFAULT 0.0,

    -- Implied Volatility
    iv REAL DEFAULT 0.0,

    -- Timestamps
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Option Chains Table (for quick chain retrieval)
CREATE TABLE IF NOT EXISTS option_chains (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    underlying TEXT NOT NULL,
    expiry_date TEXT NOT NULL,
    underlying_price REAL DEFAULT 0.0,
    atm_strike REAL DEFAULT 0.0,

    -- PCR Metrics
    pcr_oi REAL DEFAULT 0.0,                         -- Put-Call Ratio (OI)
    pcr_volume REAL DEFAULT 0.0,                     -- Put-Call Ratio (Volume)

    -- Max Pain
    max_pain_strike REAL DEFAULT 0.0,

    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(underlying, expiry_date)
);

-- Intraday Options Ticks (for high-frequency data)
CREATE TABLE IF NOT EXISTS options_ticks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    price REAL NOT NULL,
    volume INTEGER DEFAULT 0,
    oi INTEGER DEFAULT 0,
    iv REAL DEFAULT 0.0,

    FOREIGN KEY (symbol) REFERENCES option_contracts(symbol)
);

-- Option Expiries (to track available expiries)
CREATE TABLE IF NOT EXISTS option_expiries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    underlying TEXT NOT NULL,
    expiry_date TEXT NOT NULL,
    expiry_type TEXT DEFAULT 'monthly',              -- weekly, monthly, quarterly
    is_active BOOLEAN DEFAULT 1,

    UNIQUE(underlying, expiry_date)
);

-- Option Strategies (saved strategies)
CREATE TABLE IF NOT EXISTS option_strategies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    strategy_type TEXT NOT NULL,                     -- straddle, strangle, iron_condor, etc.
    underlying TEXT NOT NULL,
    expiry_date TEXT NOT NULL,

    -- Strategy parameters
    entry_time TEXT DEFAULT '09:30',
    exit_time TEXT DEFAULT '15:15',
    max_loss REAL DEFAULT 0.0,
    target_profit REAL DEFAULT 0.0,

    -- Legs stored as JSON
    legs TEXT NOT NULL,                              -- JSON array of strategy legs

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for fast queries
CREATE INDEX IF NOT EXISTS idx_options_underlying ON option_contracts(underlying);
CREATE INDEX IF NOT EXISTS idx_options_expiry ON option_contracts(expiry_date);
CREATE INDEX IF NOT EXISTS idx_options_strike ON option_contracts(strike_price);
CREATE INDEX IF NOT EXISTS idx_options_type ON option_contracts(option_type);
CREATE INDEX IF NOT EXISTS idx_options_symbol ON option_contracts(symbol);
CREATE INDEX IF NOT EXISTS idx_options_oi ON option_contracts(open_interest DESC);

CREATE INDEX IF NOT EXISTS idx_chain_underlying ON option_chains(underlying);
CREATE INDEX IF NOT EXISTS idx_chain_expiry ON option_chains(expiry_date);

CREATE INDEX IF NOT EXISTS idx_ticks_symbol ON options_ticks(symbol);
CREATE INDEX IF NOT EXISTS idx_ticks_timestamp ON options_ticks(timestamp);

CREATE INDEX IF NOT EXISTS idx_expiries_underlying ON option_expiries(underlying);
CREATE INDEX IF NOT EXISTS idx_expiries_active ON option_expiries(is_active);

-- Triggers to update timestamps
CREATE TRIGGER IF NOT EXISTS update_option_contracts_timestamp
AFTER UPDATE ON option_contracts
BEGIN
    UPDATE option_contracts SET last_updated = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_option_chains_timestamp
AFTER UPDATE ON option_chains
BEGIN
    UPDATE option_chains SET last_updated = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- Views for common queries

-- Active Expiries View
CREATE VIEW IF NOT EXISTS active_expiries AS
SELECT
    underlying,
    expiry_date,
    expiry_type,
    COUNT(*) as contracts_count
FROM option_contracts oc
JOIN option_expiries oe ON oc.underlying = oe.underlying AND oc.expiry_date = oe.expiry_date
WHERE oe.is_active = 1
GROUP BY oc.underlying, oc.expiry_date, oe.expiry_type
ORDER BY oc.underlying, oc.expiry_date;

-- ATM Options View
CREATE VIEW IF NOT EXISTS atm_options AS
SELECT
    oc.*,
    och.underlying_price,
    ABS(oc.strike_price - och.underlying_price) as distance_from_atm
FROM option_contracts oc
JOIN option_chains och ON oc.underlying = och.underlying AND oc.expiry_date = och.expiry_date
ORDER BY oc.underlying, oc.expiry_date, distance_from_atm;

-- High OI Options View (for support/resistance analysis)
CREATE VIEW IF NOT EXISTS high_oi_options AS
SELECT
    underlying,
    expiry_date,
    strike_price,
    option_type,
    open_interest,
    volume,
    last_price
FROM option_contracts
WHERE open_interest > 0
ORDER BY underlying, expiry_date, open_interest DESC;
