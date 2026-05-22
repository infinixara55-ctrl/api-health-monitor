# API Health Monitor

Monitor multiple API endpoints and report health status.

## Usage

```bash
python3 monitor.py config.json
python3 monitor.py config.json --loop 60    # check every 60s
python3 monitor.py config.json -o report.json --verbose
```

## Config Format

```json
{
  "endpoints": [
    {"name": "My API", "url": "https://api.example.com/health", "method": "GET", "timeout": 5, "expected_status": 200}
  ]
}
```

## Features

- Check multiple endpoints in one run
- Configurable timeout and expected status codes
- Continuous monitoring mode (--loop)
- Response time tracking
- JSON report export
