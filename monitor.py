#!/usr/bin/env python3
"""
API Health Monitor — Monitor multiple API endpoints and report status.
"""

import os
import sys
import json
import time
import argparse
import requests
from datetime import datetime
from pathlib import Path


def load_config(config_path):
    """Load endpoints config from JSON file."""
    if not os.path.exists(config_path):
        sys.exit(f"Config not found: {config_path}")
    with open(config_path, "r") as f:
        return json.load(f)


def check_endpoint(endpoint):
    """Check single endpoint health."""
    url = endpoint["url"]
    method = endpoint.get("method", "GET").upper()
    timeout = endpoint.get("timeout", 10)
    expected_status = endpoint.get("expected_status", 200)
    headers = endpoint.get("headers", {})

    result = {
        "name": endpoint.get("name", url),
        "url": url,
        "status": "unknown",
        "response_time_ms": None,
        "status_code": None,
        "error": None,
        "checked_at": datetime.now().isoformat(),
    }

    try:
        start = time.time()
        if method == "GET":
            resp = requests.get(url, headers=headers, timeout=timeout)
        elif method == "POST":
            resp = requests.post(url, headers=headers, json=endpoint.get("body"), timeout=timeout)
        else:
            resp = requests.request(method, url, headers=headers, timeout=timeout)

        elapsed = (time.time() - start) * 1000
        result["response_time_ms"] = round(elapsed, 1)
        result["status_code"] = resp.status_code

        if resp.status_code == expected_status:
            result["status"] = "healthy"
        else:
            result["status"] = "degraded"
            result["error"] = f"Expected {expected_status}, got {resp.status_code}"

    except requests.Timeout:
        result["status"] = "timeout"
        result["error"] = f"Timeout after {timeout}s"
    except requests.ConnectionError as e:
        result["status"] = "down"
        result["error"] = f"Connection failed: {str(e)[:100]}"
    except Exception as e:
        result["status"] = "error"
        result["error"] = str(e)[:100]

    return result


def monitor(config, verbose=False):
    """Run health check on all endpoints."""
    endpoints = config.get("endpoints", [])
    results = []

    for ep in endpoints:
        result = check_endpoint(ep)
        results.append(result)

        icon = {"healthy": "✅", "degraded": "⚠️", "down": "❌", "timeout": "⏱️"}.get(result["status"], "❓")
        line = f"  {icon} {result['name']}: {result['status']}"
        if result["response_time_ms"]:
            line += f" ({result['response_time_ms']}ms)"
        if result["error"] and verbose:
            line += f" — {result['error']}"
        print(line)

    return results


def main():
    parser = argparse.ArgumentParser(description="Monitor API endpoint health")
    parser.add_argument("config", help="JSON config file with endpoints")
    parser.add_argument("--loop", type=int, help="Check every N seconds (continuous)")
    parser.add_argument("--output", "-o", help="Save results to JSON file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show error details")
    args = parser.parse_args()

    config = load_config(args.config)

    if args.loop:
        print(f"Monitoring every {args.loop}s (Ctrl+C to stop)\n")
        while True:
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}]")
            monitor(config, args.verbose)
            time.sleep(args.loop)
    else:
        print(f"\n🏥 API Health Check — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        results = monitor(config, args.verbose)

        healthy = sum(1 for r in results if r["status"] == "healthy")
        print(f"\n  Summary: {healthy}/{len(results)} healthy")

        if args.output:
            with open(args.output, "w") as f:
                json.dump(results, f, indent=2)
            print(f"  Saved: {args.output}")


if __name__ == "__main__":
    main()
