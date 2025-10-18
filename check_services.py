#!/usr/bin/env python3
"""
Service Status Checker
Checks which services are running and on which ports
"""

import subprocess
import sys

EXPECTED_SERVICES = [
    {"name": "Configuration Service", "port": 8010},
    {"name": "Authentication Service", "port": 8005},
    {"name": "Market Data Service", "port": 8002},
    {"name": "Risk Management Service", "port": 8007},
    {"name": "Order Management Service", "port": 8006},
    {"name": "Backtest Service", "port": 8008},
    {"name": "Notification Service", "port": 8009},
    {"name": "News Analysis Service", "port": 8001},
    {"name": "Strategy Service", "port": 5002},
    {"name": "Web UI", "port": 3000},
]

def check_port(port):
    """Check if a port is in use"""
    try:
        result = subprocess.run(
            ['lsof', '-i', f':{port}'],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except:
        return False

def get_port_process(port):
    """Get the process using a port"""
    try:
        result = subprocess.run(
            ['lsof', '-i', f':{port}', '-P', '-n'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            if len(lines) > 1:
                # Parse the second line (first line is header)
                parts = lines[1].split()
                if len(parts) >= 2:
                    return f"{parts[0]} (PID: {parts[1]})"
        return "Unknown"
    except:
        return "Unknown"

def main():
    print("=" * 70)
    print("🔍 Service Status Check")
    print("=" * 70)

    running_count = 0

    for service in EXPECTED_SERVICES:
        name = service["name"]
        port = service["port"]
        is_running = check_port(port)

        if is_running:
            process = get_port_process(port)
            status = f"✅ RUNNING - {process}"
            running_count += 1
        else:
            status = "❌ NOT RUNNING"

        print(f"{name:30} Port {port:5} {status}")

    print("=" * 70)
    print(f"Summary: {running_count}/{len(EXPECTED_SERVICES)} services running")
    print("=" * 70)

    if running_count > 0 and running_count < len(EXPECTED_SERVICES):
        print("\n⚠️  Some services are running. To restart cleanly:")
        print("   ./restart_all.sh")
    elif running_count == 0:
        print("\n✅ No services running. Safe to start:")
        print("   python3 start_microservices.py")
    else:
        print("\n✅ All services are running!")
        print("   Web UI: http://localhost:3000")

if __name__ == "__main__":
    main()
