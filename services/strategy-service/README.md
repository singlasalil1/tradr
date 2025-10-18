# Options Strategy Service

Python Flask-based microservice for managing options trading strategies with CRUD operations and YAML generation.

## Features

- ✅ Complete CRUD API for options strategies
- ✅ Automatic YAML generation with 3-level hierarchy support
- ✅ File-based storage (JSON + YAML)
- ✅ CORS enabled for web UI integration
- ✅ Health check endpoint

## Quick Start

### Install Dependencies
```bash
pip3 install -r requirements.txt
```

### Start Service
```bash
# Using the start script
./start_service.sh

# Or directly
python3 api_server.py
```

Service will start on `http://localhost:5002`

## API Endpoints

### Health Check
```bash
GET /health
```

### Get All Strategies
```bash
GET /api/strategies
GET /api/strategies?type=options
```

### Get Single Strategy
```bash
GET /api/strategies/<id>
```

### Save Strategy
```bash
POST /api/strategies/save
Content-Type: application/json

{
  "strategy": {
    "name": "My Strategy",
    "strategyType": "options",
    "entryCondition": { ... },
    "exitCondition": { ... },
    ...
  }
}
```

### Update Strategy
```bash
PUT /api/strategies/<id>
Content-Type: application/json

{ ... strategy data ... }
```

### Delete Strategy
```bash
DELETE /api/strategies/<id>
```

### Get YAML Content
```bash
GET /api/strategies/yaml/<id>
```

## Strategy Data Structure

### 3-Level Hierarchy for Entry/Exit Conditions

**Level 1: Instrument Groups** (which option to trade)
```javascript
{
  tradeInstrument: "NIFTY_50000_CE",
  outerLogic: "OR",
  outerConditionGroups: [...]
}
```

**Level 2: Outer/Inner Condition Groups** (nested condition logic)
```javascript
{
  innerLogic: "OR",
  innerConditionGroups: [
    {
      conditionLogic: "AND",
      conditions: [...]
    }
  ]
}
```

**Level 3: Individual Conditions**
```javascript
{
  watchInstrument: "NIFTY",
  indicator: "RSI",
  operator: ">",
  value: "70"
}
```

## File Storage

Strategies are saved in two formats:
- **JSON**: `strategies/options/<strategy_name>_<id>.json`
- **YAML**: `strategies/options/<strategy_name>_<id>.yaml`

## Integration

This service is automatically started by `start_all_services.py` and integrated with the web UI at `http://localhost:3000`.

The web UI routes options strategies to this service (port 5002) while equity strategies use the hftbot_server (port 8003).

## Development

The service uses Flask's debug mode by default. For production, use a WSGI server like Gunicorn:

```bash
pip3 install gunicorn
gunicorn -w 4 -b 0.0.0.0:5002 api_server:app
```
