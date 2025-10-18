# Stock Discovery Service

A comprehensive microservice for stock discovery and screening with AI-ready APIs, inspired by ScanX and similar platforms. This service provides powerful stock filtering, screening, and discovery capabilities designed to work seamlessly with AI agents and MCP (Model Context Protocol) systems.

## Features

### Core Capabilities
- **Multi-Provider Support**: Integrates with Yahoo Finance, Alpha Vantage, and other financial data sources
- **Advanced Screening**: ScanX-inspired filtering with complex criteria support
- **Real-time Market Data**: Current prices, volume, and market status
- **Instrument Discovery**: Search stocks, ETFs, mutual funds, and other securities
- **AI-Ready APIs**: Optimized for AI agent consumption

### API Interfaces
- **REST API**: FastAPI-based HTTP endpoints
- **MCP Server**: Native Model Context Protocol support for AI agents
- **Batch Operations**: Efficient multi-symbol processing
- **Caching Layer**: Redis/in-memory caching for performance

### Screening & Filtering
- **Momentum Screening**: High-volume, high-change stocks
- **Sector Analysis**: Industry and sector-based filtering
- **Market Cap Categories**: Large, mid, small, micro-cap screening
- **Technical Filters**: Price ranges, volume thresholds, change percentages
- **Custom Filters**: Extensible filtering framework

## Quick Start

### Installation

```bash
# Clone or create the service directory
cd stock-discovery-service

# Install dependencies
pip install -r requirements.txt

# Set environment variables (optional)
export ALPHA_VANTAGE_API_KEY=your_api_key_here
export REDIS_URL=redis://localhost:6379
```

### Running the Service

#### REST API Server
```bash
cd src/api
python fastapi_app.py

# Or using uvicorn directly
uvicorn fastapi_app:app --host 0.0.0.0 --port 8000 --reload
```

#### MCP Server (for AI Agents)
```bash
cd src/api
python mcp_server.py
```

## API Documentation

### REST Endpoints

#### Search & Discovery
```http
GET /search?q=apple&limit=20
GET /instrument/AAPL
GET /market_data/AAPL
POST /market_data/batch
```

#### Screening & Filtering
```http
POST /screen
GET /trending?limit=50&min_change_percent=5.0
GET /high_volume?min_volume=1000000
GET /sector/Technology?limit=30
```

#### Service Information
```http
GET /status
GET /providers
GET /sectors
GET /exchanges
```

### Example API Usage

```python
import requests

# Search for stocks
response = requests.get('http://localhost:8000/search?q=tesla')
instruments = response.json()

# Get market data
response = requests.get('http://localhost:8000/market_data/TSLA')
market_data = response.json()

# Screen for high-momentum stocks
criteria = {
    "min_change_percent": 5.0,
    "min_volume": 1000000,
    "min_price": 10.0,
    "limit": 50
}
response = requests.post('http://localhost:8000/screen', json=criteria)
results = response.json()
```

### MCP Tools for AI Agents

The MCP server provides these tools for AI agents:

- `search_stocks`: Search instruments by symbol or name
- `get_stock_details`: Get detailed stock information
- `get_market_data`: Get current market data
- `screen_stocks`: Advanced stock screening
- `get_trending_stocks`: Find momentum stocks
- `get_sector_stocks`: Get stocks by sector
- `get_high_volume_stocks`: Find high-volume stocks
- `get_service_status`: Service health and status

## Configuration

### Environment Variables
```bash
# Data Providers
ALPHA_VANTAGE_API_KEY=your_key_here

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=false

# Database (optional)
DATABASE_URL=postgresql://user:pass@localhost/stock_discovery

# Cache (optional)
REDIS_URL=redis://localhost:6379

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/stock-discovery.log
```

### Configuration File
Create `config.yaml`:

```yaml
environment: production
debug: false

providers:
  - name: yfinance
    enabled: true
    is_default: true
    rate_limit: 0.1

  - name: alphavantage
    enabled: true
    api_key: ${ALPHA_VANTAGE_API_KEY}
    rate_limit: 0.2

cache:
  enabled: true
  default_ttl: 300
  market_data_ttl: 60

api:
  host: 0.0.0.0
  port: 8000
  cors_origins: ["*"]

service:
  max_workers: 3
  request_timeout: 30
```

## Architecture

### Service Components
```
├── src/
│   ├── models/           # Data models (Instrument, MarketData, etc.)
│   ├── interfaces/       # Abstract interfaces
│   ├── services/         # Core business logic
│   │   ├── stock_discovery_service.py
│   │   ├── yfinance_provider.py
│   │   ├── alpha_vantage_provider.py
│   │   └── advanced_screener.py
│   ├── api/              # API layers
│   │   ├── fastapi_app.py
│   │   └── mcp_server.py
│   ├── config/           # Configuration management
│   └── utils/            # Utilities and exceptions
```

### Data Flow
1. **Request** → API Layer (REST/MCP)
2. **Validation** → Request validation and parsing
3. **Service Layer** → Business logic and provider coordination
4. **Data Providers** → External API calls (cached)
5. **Response** → Formatted response to client

## Data Providers

### Yahoo Finance (yfinance)
- **Free**: No API key required
- **Rate Limits**: ~2000 requests/hour
- **Coverage**: US and international markets
- **Data**: Real-time quotes, company info, historical data

### Alpha Vantage (Optional)
- **API Key Required**: Free tier available
- **Rate Limits**: 5 calls/minute (free), 75 calls/minute (premium)
- **Coverage**: Global markets, extensive data
- **Data**: Real-time, historical, fundamentals, technical indicators

## Advanced Screening

### Momentum Screening
```python
# Find high-momentum stocks
criteria = AdvancedScreenerCriteria(
    numeric_filters=[
        NumericFilter("change_percent", ComparisonOperator.GREATER_EQUAL, 5.0),
        NumericFilter("volume", ComparisonOperator.GREATER_EQUAL, 1000000)
    ],
    limit=50,
    sort_by="change_percent",
    sort_desc=True
)
```

### Sector Rotation
```python
# Tech sector momentum
criteria = screener.create_sector_rotation_screen(
    hot_sectors=["Technology", "Healthcare"],
    min_change_percent=2.0,
    limit=30
)
```

### Market Cap Categories
```python
# Large-cap screening
criteria = screener.create_market_cap_screen(
    cap_category="large",  # large, mid, small, micro
    min_volume=500000,
    limit=50
)
```

## Performance & Caching

### Multi-Level Caching
- **In-Memory**: Fast access for frequent requests
- **Redis**: Distributed caching for scalability
- **TTL Management**: Different expiry times per data type

### Rate Limiting
- **Provider-Specific**: Respects each API's limits
- **Intelligent Batching**: Optimizes multi-symbol requests
- **Retry Logic**: Automatic retry with exponential backoff

## Integration Examples

### AI Agent Integration (MCP)
```python
# AI agent can use these tools directly
tools = [
    "search_stocks",
    "screen_stocks",
    "get_trending_stocks",
    "get_market_data"
]

# Example AI prompt:
# "Find high-volume technology stocks that are up more than 3% today"
```

### Python Client
```python
from stock_discovery_client import StockDiscoveryClient

client = StockDiscoveryClient("http://localhost:8000")

# Search and analyze
stocks = client.search("artificial intelligence")
trending = client.get_trending_stocks(min_change_percent=5.0)

# Advanced screening
results = client.screen_stocks({
    "sectors": ["Technology", "Healthcare"],
    "min_market_cap": 1e9,
    "min_volume": 1000000,
    "min_change_percent": 2.0
})
```

## Development

### Running Tests
```bash
pytest tests/ -v --cov=src
```

### Code Quality
```bash
# Format code
black src/ tests/
isort src/ tests/

# Lint code
flake8 src/ tests/
mypy src/
```

### Adding New Providers
1. Implement `IDataProvider` interface
2. Add provider configuration
3. Register in service initialization
4. Update tests and documentation

## Deployment

### Docker
```dockerfile
FROM python:3.11-slim

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src/ /app/src/
WORKDIR /app

EXPOSE 8000
CMD ["python", "src/api/fastapi_app.py"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  stock-discovery:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ALPHA_VANTAGE_API_KEY=${ALPHA_VANTAGE_API_KEY}
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
```

## Monitoring & Observability

### Health Checks
- `/health`: Basic service health
- `/status`: Detailed provider status
- Prometheus metrics endpoint

### Logging
- Structured logging with correlation IDs
- Provider-specific error tracking
- Performance metrics and timing

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## Support

For issues, questions, or contributions, please create an issue in the repository or contact the development team.