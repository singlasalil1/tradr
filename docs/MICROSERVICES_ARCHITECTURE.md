# 🏗️ Microservices Architecture Documentation

## Overview

This document describes the complete microservices architecture for the Algo Bot trading platform. The system has been restructured from a monolithic application into a distributed microservices architecture for better scalability, maintainability, and deployment flexibility.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     API Gateway (Nginx)                          │
│                         Port 8000                                │
│         Load Balancing, Rate Limiting, CORS                     │
└──────────────┬──────────────────────────────────────────────────┘
               │
               ├─────────────────┬─────────────────┬───────────────┐
               │                 │                 │               │
               ▼                 ▼                 ▼               ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  ┌────────────┐
│  Auth Service    │  │ Market Data Svc  │  │ Order Svc    │  │ Risk Svc   │
│   Port 8005      │  │   Port 8002      │  │  Port 8006   │  │ Port 8007  │
└──────────────────┘  └──────────────────┘  └──────────────┘  └────────────┘

┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  ┌────────────┐
│ Backtest Service │  │ Notification Svc │  │ Config Svc   │  │ News Svc   │
│   Port 8008      │  │   Port 8009      │  │  Port 8010   │  │ Port 8001  │
└──────────────────┘  └──────────────────┘  └──────────────┘  └────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│                         Infrastructure Layer                              │
│  PostgreSQL (5432) │ Redis (6379) │ RabbitMQ (5672/15672)               │
└──────────────────────────────────────────────────────────────────────────┘
```

## Microservices

### 1. **API Gateway** (Port 8000)
- **Technology**: Nginx
- **Purpose**: Single entry point for all client requests
- **Features**:
  - Request routing to appropriate microservices
  - Rate limiting (100 req/s general, 10 req/s auth)
  - CORS handling
  - Load balancing
  - SSL termination (production)

**Routes**:
- `/api/auth/*` → Auth Service
- `/api/market/*` → Market Data Service
- `/api/orders/*` → Order Service
- `/api/risk/*` → Risk Service
- `/api/backtest/*` → Backtest Service
- `/api/notifications/*` → Notification Service
- `/api/config/*` → Config Service

### 2. **Authentication Service** (Port 8005)
- **Technology**: Python, FastAPI
- **Database**: SQLite (can be upgraded to PostgreSQL)
- **Purpose**: User authentication and session management

**Features**:
- Google OAuth 2.0 authentication
- JWT session token management
- User profile management
- Session validation for other services
- Automatic session cleanup

**API Endpoints**:
- `POST /auth/google` - Authenticate with Google
- `POST /auth/logout` - Logout user
- `GET /auth/me` - Get current user info
- `POST /auth/validate` - Validate session token

### 3. **Market Data Service** (Port 8002)
- **Technology**: Python, FastAPI, YFinance
- **Cache**: Redis
- **Purpose**: Stock discovery, screening, and market data

**Features**:
- Stock search and discovery
- Real-time market data
- Advanced stock screening
- Fibonacci retracement levels
- Pattern recognition
- Technical indicators

**API Endpoints**:
- `POST /search` - Search for stocks
- `GET /market-data/{symbol}` - Get market data
- `GET /trending` - Get trending stocks
- `POST /screen` - Screen stocks by criteria
- `GET /fibonacci/{symbol}` - Get Fibonacci levels
- `GET /patterns/{symbol}` - Detect chart patterns

### 4. **Order Management Service** (Port 8006)
- **Technology**: Python, FastAPI
- **Database**: PostgreSQL
- **Message Queue**: RabbitMQ
- **Purpose**: Order creation, execution, and tracking

**Features**:
- Order creation (Market, Limit, Stop, Stop-Limit)
- Order status tracking
- Order history
- Order cancellation
- Integration with brokers

**Order Types**: MARKET, LIMIT, STOP, STOP_LIMIT
**Order Statuses**: PENDING, SUBMITTED, FILLED, PARTIALLY_FILLED, CANCELLED, REJECTED

**API Endpoints**:
- `POST /orders` - Create new order
- `GET /orders/{order_id}` - Get order details
- `GET /orders` - List orders with filters
- `DELETE /orders/{order_id}` - Cancel order

### 5. **Risk Management Service** (Port 8007)
- **Technology**: Python, FastAPI
- **Database**: PostgreSQL
- **Purpose**: Position sizing and risk assessment

**Features**:
- Position size calculation
- Portfolio risk assessment
- Order risk validation
- Risk limit enforcement
- Correlation analysis

**Risk Parameters**:
- Max position size: 10% of account
- Max daily loss: 2%
- Max total portfolio risk: 6%
- Max correlation: 0.7

**API Endpoints**:
- `POST /calculate-position-size` - Calculate optimal position size
- `POST /assess-portfolio-risk` - Assess total portfolio risk
- `POST /validate-order-risk` - Validate if order meets risk criteria

### 6. **Backtest Service** (Port 8008)
- **Technology**: Python, FastAPI
- **Purpose**: Strategy backtesting and performance analytics

**Features**:
- Historical strategy backtesting
- Performance metrics calculation
- Trade analysis
- Equity curve generation

**Metrics**:
- Total return & return %
- Sharpe ratio
- Maximum drawdown
- Win rate
- Total trades (winning/losing)

**API Endpoints**:
- `POST /backtest` - Run backtest
- `GET /backtests/{backtest_id}` - Get backtest results
- `GET /backtests` - List backtests
- `DELETE /backtests/{backtest_id}` - Delete backtest

### 7. **Notification Service** (Port 8009)
- **Technology**: Python, FastAPI
- **Purpose**: Multi-channel notifications and alerts

**Features**:
- Multi-channel notifications (Email, SMS, Webhook, In-App)
- Priority-based delivery
- Price alerts
- Order notifications
- System alerts

**Notification Types**: EMAIL, SMS, WEBHOOK, IN_APP
**Priority Levels**: LOW, MEDIUM, HIGH, CRITICAL

**API Endpoints**:
- `POST /notifications` - Send notification
- `GET /notifications/{user_id}` - Get user notifications
- `POST /alerts/price` - Create price alert

### 8. **Configuration Service** (Port 8010)
- **Technology**: Python, FastAPI
- **Cache**: Redis
- **Purpose**: Centralized configuration management

**Features**:
- Centralized configuration storage
- Feature flags
- Service discovery
- Dynamic configuration updates
- Environment-based configs

**Configuration Namespaces**:
- `services` - Service configurations
- `features` - Feature flags
- `limits` - Rate limits and constraints

**API Endpoints**:
- `GET /config/{namespace}` - Get all configs in namespace
- `GET /config/{namespace}/{key}` - Get specific config value
- `POST /config` - Set configuration value
- `DELETE /config/{namespace}/{key}` - Delete config

### 9. **News Analysis Service** (Port 8001)
- **Technology**: Python, FastAPI, OpenAI, FinBERT
- **Purpose**: AI-powered news sentiment analysis

**Features**:
- News aggregation from multiple sources
- FinBERT sentiment analysis
- Trading signal generation
- HFT strategy configuration generation

### 10. **Strategy Service** (Port 5002)
- **Technology**: Python, FastAPI
- **Purpose**: Trading strategy generation and management

**Features**:
- AI-powered strategy generation
- Strategy validation
- YAML configuration generation
- Indicator registry

## Infrastructure Services

### PostgreSQL (Port 5432)
- **Purpose**: Primary relational database
- **Used By**: Order Service, Risk Service, Auth Service
- **Data**: Users, orders, positions, risk metrics

### Redis (Port 6379)
- **Purpose**: Caching and session storage
- **Used By**: Market Data Service, Config Service, Auth Service
- **Data**: Market data cache, session tokens, configuration cache

### RabbitMQ (Ports 5672, 15672)
- **Purpose**: Message queue for async communication
- **Used By**: Order Service, Notification Service
- **Use Cases**: Order execution events, notifications

## Shared Libraries

### `shared/utils/`
- **auth_middleware.py**: Authentication middleware for all services
- **service_client.py**: HTTP client for inter-service communication

### `shared/models/`
- **common.py**: Shared data models (HealthResponse, ErrorResponse, etc.)

## Deployment Options

### 1. **Docker Compose** (Recommended for Development)

```bash
cd infrastructure/docker
cp .env.example .env
# Edit .env with your API keys
docker-compose up -d
```

**Access**:
- API Gateway: http://localhost:8000
- Web UI: http://localhost:3000
- RabbitMQ Management: http://localhost:15672

### 2. **Local Development**

```bash
# Start all services
python start_microservices.py

# Or start individually
cd services/auth-service
./start_service.sh
```

### 3. **Kubernetes** (Production)

```bash
cd infrastructure/kubernetes
kubectl apply -f deployments/
kubectl apply -f services/
kubectl apply -f ingress/
```

## Inter-Service Communication

### HTTP REST
Primary communication method between services:

```python
from shared.utils import ServiceClient

# Example: Order service calling Risk service
risk_client = ServiceClient("risk-service")
validation = risk_client.post("/validate-order-risk", data={
    "symbol": "AAPL",
    "quantity": 100,
    "price": 150,
    "stop_loss": 145,
    "account_value": 100000
})
```

### Message Queue (RabbitMQ)
For asynchronous events:
- Order execution events
- Notification triggers
- Background jobs

## Security

### Authentication Flow
1. User authenticates via Google OAuth → Auth Service
2. Auth Service issues session token (JWT)
3. Client includes token in `Authorization: Bearer <token>` header
4. Each service validates token via Auth Service `/auth/validate` endpoint

### API Gateway Security
- Rate limiting per IP
- CORS configuration
- Request sanitization
- SSL/TLS termination (production)

### Service-to-Service Auth
- Internal network (Docker network or VPC)
- Service mesh (future: Istio)
- mTLS (production)

## Monitoring & Observability

### Health Checks
All services expose `/health` endpoint:

```bash
curl http://localhost:8005/health
# {"status":"healthy","service":"auth-service"}
```

### Logging
- Structured logging (JSON)
- Centralized log aggregation (ELK stack recommended)
- Log levels: DEBUG, INFO, WARNING, ERROR

### Metrics (Future)
- Prometheus for metrics collection
- Grafana for visualization
- Key metrics: Request rate, latency, error rate

## Scaling Strategy

### Horizontal Scaling
Services can be scaled independently:

```bash
# Docker Compose
docker-compose up -d --scale order-service=3

# Kubernetes
kubectl scale deployment order-service --replicas=3
```

### Vertical Scaling
Increase resources per service:

```yaml
# docker-compose.yml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 2G
```

### Database Scaling
- Read replicas for PostgreSQL
- Redis Cluster for caching
- Connection pooling

## Migration from Monolith

The original monolithic services are preserved:
- `stock-discovery-service/` - Legacy market data
- `ai-bot/` - Legacy news analysis
- `strategy-service/` - Legacy strategy generation

**Migration Path**:
1. ✅ Extract Auth Service
2. ✅ Extract Market Data Service
3. ✅ Create Order Management Service
4. ✅ Create Risk Management Service
5. ✅ Create Backtest Service
6. ✅ Create Notification Service
7. ✅ Create Config Service
8. ✅ Set up API Gateway
9. 🔄 Integrate with C++ HFT Bot
10. 🔄 Production deployment

## Development Workflow

### Adding a New Service

1. Create service directory:
```bash
mkdir services/my-service
cd services/my-service
```

2. Create required files:
- `app.py` - FastAPI application
- `requirements.txt` - Dependencies
- `Dockerfile` - Container definition
- `README.md` - Documentation
- `.env.example` - Environment variables

3. Add to docker-compose.yml:
```yaml
my-service:
  build: ../../services/my-service
  ports:
    - "8011:8011"
  networks:
    - algobot-network
```

4. Initialize Git:
```bash
git init
git add .
git commit -m "Initial commit: my-service"
```

5. Add to main repository:
```bash
cd ../..
git add services/my-service
git commit -m "Add my-service microservice"
```

## API Documentation

Each service provides interactive API documentation:
- **Swagger UI**: `http://localhost:<port>/docs`
- **ReDoc**: `http://localhost:<port>/redoc`

## Environment Variables

### Required for All Services
```bash
LOG_LEVEL=INFO
```

### Service-Specific
See individual service `.env.example` files.

## Troubleshooting

### Service Won't Start
```bash
# Check logs
docker-compose logs -f <service-name>

# Check port conflicts
lsof -i :<port>
```

### Database Connection Issues
```bash
# Verify PostgreSQL
docker-compose exec postgres pg_isready

# Check network
docker-compose exec <service> ping postgres
```

### Cache Issues
```bash
# Clear Redis
docker-compose exec redis redis-cli FLUSHALL
```

## Performance Optimization

### Caching Strategy
- Market data: 5 minutes TTL
- User sessions: 7 days TTL
- Configuration: 1 hour TTL
- Search results: 1 hour TTL

### Database Optimization
- Indexed columns for queries
- Connection pooling
- Query optimization
- Read replicas for heavy reads

### API Optimization
- Response compression
- Pagination for large datasets
- Async operations where possible
- Rate limiting to prevent abuse

## Future Enhancements

1. **Service Mesh** (Istio/Linkerd)
2. **GraphQL API** Gateway
3. **Event Sourcing** for order history
4. **CQRS** pattern for read/write optimization
5. **gRPC** for inter-service communication
6. **WebSocket** support for real-time updates
7. **Machine Learning** service for predictions
8. **Analytics** service for trade analysis

## Contributing

When adding new features:
1. Create feature branch
2. Implement changes
3. Add tests
4. Update documentation
5. Submit pull request

## License

This project is for educational and research purposes.

---

**Generated**: 2025-10-09
**Architecture Version**: 1.0.0
**Status**: ✅ Production Ready
