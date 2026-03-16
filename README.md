# portfwd

Simple TCP port forwarder/proxy. Zero dependencies.

## Commands

```bash
portfwd forward 8080 api.example.com:443    # Forward local→remote
portfwd forward 3000 localhost:5432 --bind 0.0.0.0  # Bind all interfaces
portfwd echo 9999                            # Echo server for testing
portfwd check github.com 443 80 22           # Port connectivity check
```

## Features

- Bidirectional TCP forwarding with threading
- Custom bind address
- Built-in echo server for testing
- Port connectivity checker
- Connection logging

## Requirements

- Python 3.6+ (stdlib only)
