# 🚀 Quick Start Guide - Microservices Architecture

## Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional)
- 8GB RAM minimum
- Git

## Option 1: Docker Compose (Recommended)

### 1. Configure Environment

```bash
cd infrastructure/docker
cp .env.example .env
```

Edit `.env` and add your API keys:
```bash
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
OPENAI_API_KEY=your_openai_api_key
```

### 2. Start All Services

```bash
docker-compose up -d
```

### 3. Verify Services

```bash
# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Check health
curl http://localhost:8000/health
```

### 4. Access Services

- **Web UI**: http://localhost:3000
- **API Gateway**: http://localhost:8000
- **API Docs**: http://localhost:8005/docs (for any service)

### 5. Stop Services

```bash
docker-compose down
```

## Option 2: Local Development

### 1. Install Dependencies

```bash
# Install for each service
cd services/auth-service
pip install -r requirements.txt

# Repeat for other services
```

### 2. Start All Services

```bash
# From project root
python start_microservices.py
```

### 3. Access Services

Services will be available at:
- Auth: http://localhost:8005
- Market Data: http://localhost:8002
- Orders: http://localhost:8006
- Risk: http://localhost:8007
- Backtest: http://localhost:8008
- Notifications: http://localhost:8009
- Config: http://localhost:8010

## Testing the System

### 1. Check All Services Health

```bash
# Check API Gateway
curl http://localhost:8000/health

# Check individual services
curl http://localhost:8005/health
curl http://localhost:8002/health
curl http://localhost:8006/health
```

### 2. Test Authentication

```bash
# Get Google OAuth token (use your own token)
curl -X POST http://localhost:8005/auth/google \
  -H "Content-Type: application/json" \
  -d '{"token": "YOUR_GOOGLE_TOKEN"}'
```

### 3. Test Market Data

```bash
# Search for stocks
curl -X POST http://localhost:8002/search \
  -H "Content-Type: application/json" \
  -d '{"query": "AAPL", "limit": 5}'
```

### 4. Test Risk Calculation

```bash
# Calculate position size
curl -X POST http://localhost:8007/calculate-position-size \
  -H "Content-Type: application/json" \
  -d '{
    "account_size": 100000,
    "risk_percent": 2,
    "entry_price": 150,
    "stop_loss": 145,
    "symbol": "AAPL"
  }'
```

### 5. Create an Order

```bash
# Create order
curl -X POST http://localhost:8006/orders \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "AAPL",
    "side": "buy",
    "order_type": "limit",
    "quantity": 100,
    "price": 150
  }'
```

## Common Commands

### Docker Compose

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f <service-name>

# Restart service
docker-compose restart <service-name>

# Rebuild service
docker-compose build --no-cache <service-name>

# Scale service
docker-compose up -d --scale order-service=3
```

### Database Access

```bash
# PostgreSQL
docker-compose exec postgres psql -U algobot -d algobot

# Redis
docker-compose exec redis redis-cli

# RabbitMQ Management UI
open http://localhost:15672
# Login: algobot / algobot123
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port
lsof -i :8005

# Kill process
kill -9 <PID>
```

### Service Won't Start

```bash
# Check logs
docker-compose logs <service-name>

# Restart service
docker-compose restart <service-name>

# Rebuild and restart
docker-compose up -d --build <service-name>
```

### Database Connection Failed

```bash
# Check PostgreSQL is running
docker-compose exec postgres pg_isready

# Restart PostgreSQL
docker-compose restart postgres
```

### Clear All Data

```bash
# Stop and remove volumes
docker-compose down -v

# Start fresh
docker-compose up -d
```

## API Documentation

Each service provides interactive documentation:

- **Auth Service**: http://localhost:8005/docs
- **Market Data**: http://localhost:8002/docs
- **Order Service**: http://localhost:8006/docs
- **Risk Service**: http://localhost:8007/docs
- **Backtest**: http://localhost:8008/docs
- **Notifications**: http://localhost:8009/docs
- **Config Service**: http://localhost:8010/docs

## Architecture Overview

```
┌─────────────┐
│  API Gateway│ :8000
└──────┬──────┘
       │
   ┌───┴────┬──────────┬──────────┐
   │        │          │          │
┌──▼───┐ ┌─▼──┐  ┌────▼───┐ ┌───▼────┐
│ Auth │ │Data│  │ Orders │ │  Risk  │
│:8005 │ │8002│  │  8006  │ │  8007  │
└──────┘ └────┘  └────────┘ └────────┘
```

## Next Steps

1. Read [MICROSERVICES_ARCHITECTURE.md](MICROSERVICES_ARCHITECTURE.md) for detailed architecture
2. Explore API documentation at `/docs` endpoints
3. Review individual service READMEs in `services/` directories
4. Check `infrastructure/docker/README.md` for deployment details

## Support

For issues or questions:
1. Check service logs: `docker-compose logs -f <service>`
2. Review documentation in `MICROSERVICES_ARCHITECTURE.md`
3. Check individual service README files

---

**Last Updated**: 2025-10-09
**Architecture Version**: 1.0.0
