# ha-control

A command-line tool for controlling Home Assistant devices via the REST API.

`ha-control` gives you fast, scriptable access to your Home Assistant instance from the terminal. No browser needed — just your shell.

## Features

- **Light control** — list, inspect, turn on/off with color, brightness, and transitions
- **Raw service calls** — call any Home Assistant service directly
- **JSON output** — pipe structured data to `jq`, scripts, or other tools
- **Rich terminal output** — formatted tables and entity details via Rich

## Quick install

```bash
# Clone the repo
git clone https://github.com/svetzal/home-automation.git && cd home-automation

# Install with uv
uv pip install -e .
```

## Quick start

```bash
# List all lights
ha light ls

# Turn on a light at 50% brightness
ha light on light.bedroom -b 128

# Get full state of a light as JSON
ha --json light get light.bedroom

# Call any HA service directly
ha raw light turn_on '{"entity_id": "light.bedroom", "brightness": 200}'
```

See [Getting Started](getting-started.md) for full setup instructions.
