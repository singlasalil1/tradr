#!/usr/bin/env python3
"""
Microservices Orchestration Script
Starts all microservices in the correct order with health checks
"""

import subprocess
import time
import sys
import os
from pathlib import Path
import signal
import logging
import requests

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Service configurations in startup order
MICROSERVICES = [
    {
        "name": "Configuration Service",
        "directory": "services/config-service",
        "script": "app.py",
        "port": 8010,
        "startup_delay": 2,
        "critical": True
    },
    {
        "name": "Authentication Service",
        "directory": "services/auth-service",
        "script": "app.py",
        "port": 8005,
        "startup_delay": 2,
        "critical": True
    },
    {
        "name": "Market Data Service",
        "directory": "services/market-data-service",
        "script": "app.py",
        "port": 8002,
        "startup_delay": 2,
        "critical": True
    },
    {
        "name": "Risk Management Service",
        "directory": "services/risk-management-service",
        "script": "app.py",
        "port": 8007,
        "startup_delay": 2,
        "critical": True
    },
    {
        "name": "Order Management Service",
        "directory": "services/order-management-service",
        "script": "app.py",
        "port": 8006,
        "startup_delay": 2,
        "critical": True
    },
    {
        "name": "Backtest Service",
        "directory": "services/backtest-service",
        "script": "app.py",
        "port": 8008,
        "startup_delay": 2,
        "critical": False
    },
    {
        "name": "Notification Service",
        "directory": "services/notification-service",
        "script": "app.py",
        "port": 8009,
        "startup_delay": 2,
        "critical": False
    },
    {
        "name": "News Analysis Service",
        "directory": "services/ai-analysis-service",
        "script": "start_api.py",
        "port": 8001,
        "startup_delay": 3,
        "critical": False
    },
    {
        "name": "Strategy Service",
        "directory": "services/strategy-service",
        "script": "api_server.py",
        "port": 5002,
        "startup_delay": 2,
        "critical": False
    },
    {
        "name": "Web UI",
        "directory": "services/web-ui",
        "script": "start_ui.py",
        "port": 3000,
        "startup_delay": 4,
        "critical": False
    }
]

# Global list to track running processes
running_processes = []

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    logger.info("Shutdown signal received. Stopping all services...")
    stop_all_services()
    sys.exit(0)

def stop_all_services():
    """Stop all running services"""
    for process in running_processes:
        if process.poll() is None:  # Process is still running
            logger.info(f"Terminating process {process.pid}")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning(f"Force killing process {process.pid}")
                process.kill()

def check_port_available(port):
    """Check if a port is available"""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('localhost', port))
            return True
        except OSError:
            return False

def start_service(service_config):
    """Start a single service"""
    service_name = service_config["name"]
    directory = service_config["directory"]
    port = service_config["port"]

    logger.info(f"Starting {service_name}...")

    # Check if port is available
    if not check_port_available(port):
        logger.warning(f"Port {port} is already in use. Skipping {service_name}")
        return None

    # Change to service directory
    service_path = Path(__file__).parent / directory
    if not service_path.exists():
        logger.error(f"Service directory not found: {service_path}")
        return None

    try:
        script = service_config["script"]
        script_path = service_path / script

        if not script_path.exists():
            logger.error(f"Startup script not found: {script_path}")
            return None

        cmd = [sys.executable, str(script)]

        # Get environment variables
        env = os.environ.copy()

        # Start the service process
        process = subprocess.Popen(
            cmd,
            cwd=str(service_path),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            env=env
        )

        running_processes.append(process)
        logger.info(f"✓ {service_name} started (PID: {process.pid}, Port: {port})")
        return process

    except Exception as e:
        logger.error(f"Failed to start {service_name}: {e}")
        return None

def check_service_health(port, service_name, max_retries=10):
    """Check if service is responding on its port"""
    for attempt in range(max_retries):
        try:
            response = requests.get(f"http://localhost:{port}/health", timeout=2)
            if response.status_code == 200:
                logger.info(f"✓ {service_name} is healthy")
                return True
        except requests.exceptions.RequestException:
            pass

        if attempt < max_retries - 1:
            logger.info(f"Waiting for {service_name}... ({attempt + 1}/{max_retries})")
            time.sleep(2)

    logger.warning(f"⚠ {service_name} health check failed")
    return False

def main():
    """Main function to start all microservices"""
    logger.info("🚀 Starting Microservices Architecture")
    logger.info("=" * 60)

    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Start all services
    failed_critical = False
    for service_config in MICROSERVICES:
        process = start_service(service_config)

        if process is None:
            if service_config.get("critical", False):
                logger.error(f"Critical service failed to start: {service_config['name']}")
                failed_critical = True
                break
        else:
            # Wait before starting next service
            time.sleep(service_config["startup_delay"])

    if failed_critical:
        logger.error("Critical service failure. Stopping all services.")
        stop_all_services()
        return 1

    logger.info("=" * 60)
    logger.info("🎯 All services started! Performing health checks...")
    logger.info("=" * 60)

    # Check health of all services
    healthy_count = 0
    for service_config in MICROSERVICES:
        if check_service_health(service_config["port"], service_config["name"]):
            healthy_count += 1

    logger.info("=" * 60)
    logger.info(f"✅ {healthy_count}/{len(MICROSERVICES)} services are healthy")
    logger.info("=" * 60)
    logger.info("🌐 Service URLs:")
    logger.info("   • Web UI:                http://localhost:3000")
    logger.info("   • API Gateway (Nginx):   http://localhost:8000")
    logger.info("   • Auth Service:          http://localhost:8005")
    logger.info("   • Market Data:           http://localhost:8002")
    logger.info("   • Order Management:      http://localhost:8006")
    logger.info("   • Risk Management:       http://localhost:8007")
    logger.info("   • Backtest:              http://localhost:8008")
    logger.info("   • Notifications:         http://localhost:8009")
    logger.info("   • Configuration:         http://localhost:8010")
    logger.info("   • News Analysis:         http://localhost:8001")
    logger.info("   • Strategy:              http://localhost:5002")
    logger.info("=" * 60)
    logger.info("📚 API Documentation (add /docs to any service URL)")
    logger.info("=" * 60)
    logger.info("🐳 Docker Alternative:")
    logger.info("   cd infrastructure/docker && docker-compose up -d")
    logger.info("=" * 60)
    logger.info("🛑 Press Ctrl+C to stop all services")

    # Keep the script running
    try:
        while True:
            time.sleep(1)
            # Check if any critical process has died
            for i, process in enumerate(running_processes):
                if process.poll() is not None:
                    service_name = MICROSERVICES[i]["name"]
                    is_critical = MICROSERVICES[i].get("critical", False)
                    if is_critical:
                        logger.error(f"💥 Critical service {service_name} stopped!")
                        stop_all_services()
                        return 1
                    else:
                        logger.warning(f"⚠ Service {service_name} stopped")
    except KeyboardInterrupt:
        pass

    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
