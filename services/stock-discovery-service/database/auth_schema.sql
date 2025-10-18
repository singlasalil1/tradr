-- Authentication and User Management Schema
-- Stores user information and authentication tokens

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,  -- UUID
    email TEXT UNIQUE NOT NULL,
    name TEXT,
    picture TEXT,  -- Profile picture URL from Google
    google_id TEXT UNIQUE,  -- Google OAuth user ID
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,
    settings TEXT  -- JSON string for user preferences
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_google_id ON users(google_id);

-- User strategies table
CREATE TABLE IF NOT EXISTS user_strategies (
    id TEXT PRIMARY KEY,  -- UUID
    user_id TEXT NOT NULL,
    name TEXT NOT NULL,
    symbol TEXT NOT NULL,
    description TEXT,
    strategy_type TEXT CHECK(strategy_type IN ('equity', 'options')) DEFAULT 'equity',

    -- Strategy configuration (JSON strings)
    entry_conditions TEXT,  -- JSON array of conditions
    exit_conditions TEXT,   -- JSON array of conditions
    indicators TEXT,        -- JSON object of indicator settings
    risk_management TEXT,   -- JSON object of risk settings
    broker_config TEXT,     -- JSON object of broker settings

    -- Options-specific fields
    options_legs TEXT,      -- JSON array of option legs for options strategies
    underlying TEXT,        -- Underlying symbol for options
    expiry_date TEXT,       -- Expiry date for options

    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_user_strategies_user_id ON user_strategies(user_id);
CREATE INDEX IF NOT EXISTS idx_user_strategies_symbol ON user_strategies(symbol);
CREATE INDEX IF NOT EXISTS idx_user_strategies_type ON user_strategies(strategy_type);

-- User backtest results table
CREATE TABLE IF NOT EXISTS user_backtests (
    id TEXT PRIMARY KEY,  -- UUID
    user_id TEXT NOT NULL,
    strategy_id TEXT NOT NULL,

    -- Backtest parameters
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    initial_capital REAL NOT NULL,

    -- Backtest results (JSON string)
    results TEXT NOT NULL,  -- JSON object with all metrics

    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    execution_time_ms REAL,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (strategy_id) REFERENCES user_strategies(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_user_backtests_user_id ON user_backtests(user_id);
CREATE INDEX IF NOT EXISTS idx_user_backtests_strategy_id ON user_backtests(strategy_id);

-- Session tokens table (for managing user sessions)
CREATE TABLE IF NOT EXISTS user_sessions (
    id TEXT PRIMARY KEY,  -- Session token
    user_id TEXT NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_expires_at ON user_sessions(expires_at);
