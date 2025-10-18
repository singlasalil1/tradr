"""Shared utilities for microservices"""

from .auth_middleware import verify_token
from .service_client import ServiceClient

__all__ = ["verify_token", "ServiceClient"]
