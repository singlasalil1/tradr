# Shared Libraries

Common utilities and models shared across all microservices.

## Structure

```
shared/
├── models/          # Shared data models
│   ├── common.py    # Common response models
│   └── __init__.py
├── utils/           # Shared utilities
│   ├── auth_middleware.py   # Authentication middleware
│   ├── service_client.py    # Inter-service communication
│   └── __init__.py
└── proto/           # gRPC protocol definitions (future)
```

## Usage

### Authentication Middleware

```python
from fastapi import Depends
from shared.utils import verify_token

@app.get("/protected")
async def protected_route(user = Depends(verify_token)):
    return {"user_id": user["user_id"]}
```

### Service Client

```python
from shared.utils import ServiceClient

# Create client for another service
risk_client = ServiceClient("risk-service")

# Make request
result = risk_client.post("/calculate-position-size", data={
    "account_size": 100000,
    "risk_percent": 2,
    "entry_price": 150,
    "stop_loss": 145,
    "symbol": "AAPL"
})
```

### Common Models

```python
from shared.models import HealthResponse, ServiceStatus

@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status=ServiceStatus.HEALTHY,
        service="my-service"
    )
```

## Installation

To use shared libraries in a microservice:

```bash
# From service directory
pip install -e ../../shared
```

Or add to requirements.txt:
```
-e ../../shared
```
