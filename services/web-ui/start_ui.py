#!/usr/bin/env python3
"""
Startup script for Web UI
Builds and serves the React application
"""

import subprocess
import sys
import os
import logging
from pathlib import Path
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_command(command, cwd=None, check=True):
    """Run a shell command and return the result"""
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            check=check,
            capture_output=True,
            text=True,
            shell=True
        )
        return result
    except subprocess.CalledProcessError as e:
        logger.error(f"Command failed: {command}")
        logger.error(f"Error output: {e.stderr}")
        raise

def check_node_npm():
    """Check if Node.js and npm are installed"""
    try:
        node_result = run_command("node --version")
        npm_result = run_command("npm --version")
        logger.info(f"Node.js version: {node_result.stdout.strip()}")
        logger.info(f"npm version: {npm_result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError:
        logger.error("Node.js or npm not found. Please install Node.js from https://nodejs.org/")
        return False

def install_dependencies():
    """Install npm dependencies"""
    logger.info("Installing npm dependencies...")
    try:
        result = run_command("npm install", cwd=Path(__file__).parent)
        logger.info("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        logger.error("Failed to install dependencies")
        return False

def build_app():
    """Build the React application"""
    logger.info("Building React application...")
    try:
        result = run_command("npm run build", cwd=Path(__file__).parent)
        logger.info("Build completed successfully")
        return True
    except subprocess.CalledProcessError:
        logger.error("Build failed")
        return False

def start_dev_server():
    """Start the development server"""
    logger.info("Starting development server...")
    try:
        # Start Vite dev server
        subprocess.run(
            ["npm", "run", "dev"],
            cwd=Path(__file__).parent,
            check=False
        )
    except KeyboardInterrupt:
        logger.info("Development server stopped")
    except Exception as e:
        logger.error(f"Failed to start dev server: {e}")

def start_production_server():
    """Start the production server"""
    logger.info("Starting production server...")
    try:
        # Start Node.js production server
        subprocess.run(
            ["npm", "start"],
            cwd=Path(__file__).parent,
            check=False
        )
    except KeyboardInterrupt:
        logger.info("Production server stopped")
    except Exception as e:
        logger.error(f"Failed to start production server: {e}")

def main():
    """Main function"""
    logger.info("🚀 Starting Web UI for Algo Bot")

    # Check if we're in the right directory
    current_dir = Path(__file__).parent
    if not (current_dir / "package.json").exists():
        logger.error("package.json not found. Make sure you're in the web-ui directory")
        return 1

    # Check Node.js and npm
    if not check_node_npm():
        return 1

    # Check if node_modules exists
    if not (current_dir / "node_modules").exists():
        logger.info("node_modules not found. Installing dependencies...")
        if not install_dependencies():
            return 1

    # Determine mode based on command line arguments
    mode = "dev"  # Default to development mode
    if len(sys.argv) > 1:
        if sys.argv[1] == "prod" or sys.argv[1] == "production":
            mode = "prod"
        elif sys.argv[1] == "dev" or sys.argv[1] == "development":
            mode = "dev"

    logger.info(f"Starting in {mode} mode")

    if mode == "prod":
        # Production mode: build and serve
        if build_app():
            logger.info("🌐 Starting production server on http://localhost:3000")
            start_production_server()
    else:
        # Development mode: start dev server
        logger.info("🔧 Starting development server on http://localhost:3000")
        logger.info("📱 Web UI will be available at http://localhost:3000")
        logger.info("🔄 Hot reload enabled for development")
        start_dev_server()

    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        logger.info("Startup interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        sys.exit(1)