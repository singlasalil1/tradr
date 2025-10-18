"""
Shared service client for inter-service communication
"""

import requests
import logging
from typing import Dict, Optional, Any
import os

logger = logging.getLogger(__name__)

class ServiceClient:
    """HTTP client for inter-service communication"""

    def __init__(self, service_name: str, base_url: Optional[str] = None):
        self.service_name = service_name
        self.base_url = base_url or os.getenv(f"{service_name.upper()}_URL")
        if not self.base_url:
            # Default to docker compose service name
            port = self._get_default_port(service_name)
            self.base_url = f"http://{service_name}:{port}"

    def _get_default_port(self, service_name: str) -> int:
        """Get default port for a service"""
        ports = {
            "auth-service": 8005,
            "market-data-service": 8002,
            "order-service": 8006,
            "risk-service": 8007,
            "backtest-service": 8008,
            "notification-service": 8009,
            "config-service": 8010,
        }
        return ports.get(service_name, 8000)

    def get(self, endpoint: str, headers: Optional[Dict] = None, **kwargs) -> Dict:
        """Make GET request to service"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.get(url, headers=headers, timeout=10, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling {self.service_name}: {e}")
            raise

    def post(self, endpoint: str, data: Optional[Dict] = None,
             headers: Optional[Dict] = None, **kwargs) -> Dict:
        """Make POST request to service"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.post(url, json=data, headers=headers, timeout=10, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling {self.service_name}: {e}")
            raise

    def put(self, endpoint: str, data: Optional[Dict] = None,
            headers: Optional[Dict] = None, **kwargs) -> Dict:
        """Make PUT request to service"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.put(url, json=data, headers=headers, timeout=10, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling {self.service_name}: {e}")
            raise

    def delete(self, endpoint: str, headers: Optional[Dict] = None, **kwargs) -> Dict:
        """Make DELETE request to service"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.delete(url, headers=headers, timeout=10, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling {self.service_name}: {e}")
            raise
