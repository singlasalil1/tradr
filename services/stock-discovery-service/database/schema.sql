-- Stock Discovery Database Schema
-- SQLite database for fast stock search and metadata

CREATE TABLE IF NOT EXISTS stocks (
    symbol TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    sector TEXT,
    industry TEXT,
    exchange TEXT,
    market_cap REAL,
    country TEXT,
    website TEXT,
    logo_url TEXT,

    -- Price data (updated daily)
    current_price REAL,
    change_percent REAL,
    volume INTEGER,
    day_high REAL,
    day_low REAL,
    week_52_high REAL,
    week_52_low REAL,

    -- Fundamentals
    pe_ratio REAL,
    dividend_yield REAL,
    beta REAL,
    eps REAL,

    -- Search optimization
    search_text TEXT,  -- Lowercase name + symbol for fuzzy search
    popularity INTEGER DEFAULT 0,

    -- Metadata
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for fast search
CREATE INDEX IF NOT EXISTS idx_search ON stocks(search_text);
CREATE INDEX IF NOT EXISTS idx_symbol ON stocks(symbol);
CREATE INDEX IF NOT EXISTS idx_sector ON stocks(sector);
CREATE INDEX IF NOT EXISTS idx_exchange ON stocks(exchange);
CREATE INDEX IF NOT EXISTS idx_popularity ON stocks(popularity DESC);
CREATE INDEX IF NOT EXISTS idx_market_cap ON stocks(market_cap DESC);

-- Full-text search index
CREATE VIRTUAL TABLE IF NOT EXISTS stocks_fts USING fts5(
    symbol,
    name,
    description,
    content=stocks,
    content_rowid=rowid
);

-- Triggers to keep FTS index in sync
CREATE TRIGGER IF NOT EXISTS stocks_fts_insert AFTER INSERT ON stocks BEGIN
    INSERT INTO stocks_fts(rowid, symbol, name, description)
    VALUES (new.rowid, new.symbol, new.name, new.description);
END;

CREATE TRIGGER IF NOT EXISTS stocks_fts_delete AFTER DELETE ON stocks BEGIN
    DELETE FROM stocks_fts WHERE rowid = old.rowid;
END;

CREATE TRIGGER IF NOT EXISTS stocks_fts_update AFTER UPDATE ON stocks BEGIN
    DELETE FROM stocks_fts WHERE rowid = old.rowid;
    INSERT INTO stocks_fts(rowid, symbol, name, description)
    VALUES (new.rowid, new.symbol, new.name, new.description);
END;
