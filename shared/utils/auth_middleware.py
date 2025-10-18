"""
Shared authentication middleware for microservices
"""

from fastapi import HTTPException, Header
from typing import Optional, Dict
import requests
import logging
import os

logger = logging.getLogger(__name__)

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8005")

async def verify_token(authorization: Optional[str] = Header(None)) -> Dict:
    """
    Verify authentication token with auth service
    Used by all microservices to validate user sessions
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        # Call auth service to validate token
        response = requests.post(
            f"{AUTH_SERVICE_URL}/auth/validate",
            headers={"Authorization": authorization},
            timeout=5
        )

        if response.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        data = response.json()
        if not data.get("valid"):
            raise HTTPException(status_code=401, detail="Invalid token")

        return data.get("user", {})

    except requests.exceptions.RequestException as e:
        logger.error(f"Error validating token: {e}")
        raise HTTPException(status_code=503, detail="Authentication service unavailable")
