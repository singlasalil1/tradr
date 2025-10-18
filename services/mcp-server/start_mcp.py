#!/usr/bin/env python3
"""
Startup script for Central MCP Server
"""

import uvicorn
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    """Start the Central MCP Server"""
    logger.info("Starting Central MCP Server...")

    try:
        uvicorn.run(
            "mcp_server:app",
            host="0.0.0.0",
            port=8000,
            log_level="info",
            reload=True,  # Enable auto-reload during development
            access_log=True
        )
    except KeyboardInterrupt:
        logger.info("Server shutdown requested by user")
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        raise

if __name__ == "__main__":
    main()