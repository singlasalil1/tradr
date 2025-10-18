# Strategy File API

A Flask-based API service that handles saving trading strategy files to the filesystem.

## Overview

This service provides an endpoint to save trading strategies (both options and equity) as JSON and YAML files to the HFT bot's configuration directory. It runs on port 8003 and is integrated with the Options Strategy Builder UI.

## Features

- **File Storage**: Saves strategies as both JSON and YAML files
- **Folder Organization**: Automatically organizes strategies by type
  - `hftbot/config/strategies/options/` for options strategies
  - `hftbot/config/strategies/equity/` for equity strategies
- **Auto-directory Creation**: Creates necessary directories if they don't exist
- **YAML Generation**: Generates YAML from strategy object if not provided
- **CORS Enabled**: Accepts requests from web UI

## API Endpoints

### Health Check
```bash
GET /health
```

Returns service status.

**Response:**
```json
{
  "status": "healthy",
  "service": "strategy-file-api",
  "port": 8003
}
```

### Save Strategy
```bash
POST /api/strategies/save
```

Saves a trading strategy to the filesystem.

**Request Body:**
```json
{
  "strategy": {
    "name": "My Options Strategy",
    "strategyType": "options",
    "selectedSpots": ["NIFTY", "BANKNIFTY"],
    "selectedOptions": [...],
    "indicators": [...],
    "goZone": {...},
    "basicConditions": [...],
    "yaml": "# YAML content here..."
  },
  "paths": {
    "json": "strategies/options/my_strategy_123.json",
    "yaml": "strategies/options/my_strategy_123.yaml"
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Strategy files saved successfully",
  "files": {
    "json": "/path/to/strategies/options/my_strategy_123.json",
    "yaml": "/path/to/strategies/options/my_strategy_123.yaml"
  }
}
```

## File Structure

Strategy files are saved with the following structure:

```
hftbot/config/
└── strategies/
    ├── options/
    │   ├── strategy_name_123.json
    │   └── strategy_name_123.yaml
    └── equity/
        ├── strategy_name_456.json
        └── strategy_name_456.yaml
```

## Starting the Service

### Standalone
```bash
cd stock-discovery-service
python3 strategy_file_api.py
```

### Via startup script
```bash
cd stock-discovery-service
./start_strategy_api.py
```

### Via main service starter
```bash
cd /path/to/algo-bot
python3 start_all_services.py
```

The service will be started automatically on port 8003 along with other services.

## Integration

The Strategy File API is integrated with:

1. **Options Strategy Builder** (`web-ui/src/components/options/OptionsStrategyBuilder.jsx`)
   - Generates YAML configuration using `yamlGenerator.js`
   - Calls `/api/strategies/save` endpoint when user saves a strategy

2. **Strategy Service** (`web-ui/src/services/strategyService.js`)
   - `saveStrategyToFile()` function handles the API call
   - Passes strategy data and file paths to the endpoint

## YAML Structure

For options strategies, the YAML includes:

```yaml
name: Strategy Name
strategy_type: options

broker:
  type: paper
  trading_mode: paper
  initial_capital: 100000.0
  enable_real_orders: false

spot_instruments:
- symbol: NIFTY
  exchange: NSE

options_instruments:
- symbol: NIFTY
  strike: 19500
  option_type: CE
  premium: 150
  exchange: NFO

indicators:
  indicator_1:
    type: RSI
    params:
      period: 14

go_zone:
  enabled: true
  min: 19000
  max: 20000

basic_conditions:
- instrument: NIFTY
  indicator: RSI
  operator: '>'
  value: 50

target_logic:
  type: percentage
  value: 5
```

## Error Handling

The API handles the following errors:

- **400 Bad Request**: Missing data, strategy, or paths
- **500 Internal Server Error**: File system errors, directory creation failures

## Dependencies

- Flask
- flask-cors
- PyYAML
- pathlib

## Logging

The service uses Python's logging module to log:
- Service startup
- Strategy save requests
- File creation events
- Errors and exceptions

## Notes

- This service replaces the C++ HFT Bot Server on port 8003
- The service is designed to work with the React-based web UI
- All file paths are relative to `hftbot/config/` directory
