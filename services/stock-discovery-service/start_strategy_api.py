#!/usr/bin/env python3
"""
Startup script for Strategy File API Server
Runs on port 8003
"""

import os
import sys
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Import and run the app
from strategy_file_api import app, logger

if __name__ == '__main__':
    port = 8003
    logger.info(f"Starting Strategy File API server on port {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
