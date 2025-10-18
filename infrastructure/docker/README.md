# Docker Compose Infrastructure

Complete Docker Compose setup for the Algo Bot microservices ecosystem.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    API Gateway (8000)                    │
│                   Nginx Load Balancer                    │
└────────────┬────────────────────────────────────────────┘
             │
    ┌────────┴────────┐
    │                 │
    ▼                 ▼
┌─────────┐      ┌──────────────┐
│Services │      │Infrastructure│
└─────────┘      └──────────────┘
    │                 │
    ├─ Auth (8005)    ├─ PostgreSQL (5432)
    ├─ Market (8002)  ├─ Redis (6379)
    ├─ Orders (8006)  └─ RabbitMQ (5672)
    ├─ Risk (8007)
    ├─ Backtest (8008)
    ├─ Notifications (8009)
    ├─ Config (8010)
    ├─ News (8001)
    └─ Strategy (5002)
```

## Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 8GB RAM minimum
- 20GB disk space

## Quick Start

### 1. Configure Environment Variables

```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 2. Start All Services

```bash
# Build and start all services
docker-compose up --build -d

# View logs
docker-compose logs -f

# Check service health
docker-compose ps
```

### 3. Access Services

- **API Gateway**: http://localhost:8000
- **Web UI**: http://localhost:3000
- **RabbitMQ Management**: http://localhost:15672 (user: algobot, pass: algobot123)
- **Service Health**: http://localhost:8000/health

## Services

### Core Services
| Service | Port | Description |
|---------|------|-------------|
| API Gateway | 8000 | Nginx reverse proxy |
| Auth Service | 8005 | Authentication & sessions |
| Market Data | 8002 | Stock data & screening |
| Order Management | 8006 | Order execution |
| Risk Management | 8007 | Risk assessment |
| Backtest | 8008 | Strategy backtesting |
| Notifications | 8009 | Alerts & messaging |
| Config | 8010 | Configuration management |
| News Analysis | 8001 | AI news analysis |
| Strategy | 5002 | Strategy generation |
| Web UI | 3000 | Frontend dashboard |

### Infrastructure
| Service | Port | Description |
|---------|------|-------------|
| PostgreSQL | 5432 | Primary database |
| Redis | 6379 | Caching layer |
| RabbitMQ | 5672 | Message queue |
| RabbitMQ UI | 15672 | Management interface |

## Management Commands

### Start/Stop Services
```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Restart specific service
docker-compose restart auth-service
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f auth-service

# Last 100 lines
docker-compose logs --tail=100 -f
```

### Scale Services
```bash
# Scale order service to 3 instances
docker-compose up -d --scale order-service=3
```

### Database Access
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U algobot -d algobot

# Connect to Redis
docker-compose exec redis redis-cli
```

### Rebuild Services
```bash
# Rebuild all services
docker-compose build --no-cache

# Rebuild specific service
docker-compose build --no-cache auth-service
```

## Health Checks

All services include health checks. Check status:

```bash
docker-compose ps
```

Green status = healthy
Red/Yellow = unhealthy (check logs)

## Networking

All services run on the `algobot-network` bridge network. Services can communicate using container names:

```python
# Example: Auth service calling config service
config_url = "http://config-service:8010/config/features"
```

## Volumes

Persistent data is stored in Docker volumes:

- `postgres_data`: Database files
- `redis_data`: Cache data
- `rabbitmq_data`: Message queue data
- `auth_data`: Authentication database

### Backup Volumes
```bash
# Backup PostgreSQL
docker-compose exec postgres pg_dump -U algobot algobot > backup.sql

# Restore
cat backup.sql | docker-compose exec -T postgres psql -U algobot -d algobot
```

## Production Deployment

### 1. Security Hardening
- Change default passwords in `.env`
- Enable SSL/TLS
- Configure firewall rules
- Use secrets management (Docker Secrets or Vault)

### 2. Resource Limits
Add resource limits to docker-compose.yml:

```yaml
deploy:
  resources:
    limits:
      cpus: '0.5'
      memory: 512M
```

### 3. Monitoring
- Add Prometheus for metrics
- Add Grafana for dashboards
- Configure log aggregation (ELK stack)

## Troubleshooting

### Service won't start
```bash
# Check logs
docker-compose logs <service-name>

# Check health
docker-compose exec <service-name> curl localhost:<port>/health
```

### Database connection issues
```bash
# Verify PostgreSQL is running
docker-compose exec postgres pg_isready

# Check connection from service
docker-compose exec auth-service ping postgres
```

### Port conflicts
```bash
# Change port in docker-compose.yml
ports:
  - "8080:8000"  # Map to different host port
```

## Development Tips

### Hot Reload
Mount code as volumes for development:

```yaml
volumes:
  - ../../services/auth-service:/app
```

### Debug Mode
Add debug environment variables:

```yaml
environment:
  LOG_LEVEL: DEBUG
  DEBUG: "true"
```

## Clean Up

```bash
# Stop and remove everything
docker-compose down -v --remove-orphans

# Remove unused images
docker system prune -a
```
