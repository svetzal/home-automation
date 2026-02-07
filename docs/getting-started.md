# Getting Started

## Prerequisites

- Python 3.11+
- A running Home Assistant instance
- A Home Assistant long-lived access token

## Creating a Home Assistant token

1. Open your Home Assistant web UI
2. Click your profile icon (bottom-left)
3. Scroll to **Long-Lived Access Tokens**
4. Click **Create Token**, give it a name (e.g. "ha-control CLI")
5. Copy the token — you won't be able to see it again

## Installation

```bash
# Clone the repo
git clone https://github.com/svetzal/home-automation.git && cd home-automation

# Install with uv (recommended)
uv pip install -e .

# Or with pip
pip install -e .
```

## Configuration

`ha-control` needs two environment variables:

| Variable   | Description                                      | Example                        |
|------------|--------------------------------------------------|--------------------------------|
| `HA_URL`   | Base URL of your Home Assistant instance         | `http://homeassistant.local:8123` |
| `HA_TOKEN` | Long-lived access token                          | `eyJhbGciOiJI...`             |

### Using a `.env` file (recommended)

Create a `.env` file in your project directory:

```bash
HA_URL=http://homeassistant.local:8123
HA_TOKEN=your-long-lived-access-token
```

!!! warning "Keep your `.env` file private"
    The `.env` file contains your HA access token. Make sure it's listed in `.gitignore` (it is by default) and never commit it to version control.

`ha-control` walks up the directory tree from your current working directory looking for a `.env` file. This means you can run `ha` from any subdirectory and it will still find your configuration.

### Using environment variables

Alternatively, export the variables directly:

```bash
export HA_URL=http://homeassistant.local:8123
export HA_TOKEN=your-long-lived-access-token
```

## Verify your setup

```bash
# List all lights — if this works, you're connected
ha light ls
```

If you see a table of lights, you're good to go. If you get an error:

- **"missing environment variable(s)"** — check that `HA_URL` and `HA_TOKEN` are set
- **"cannot connect to Home Assistant"** — verify `HA_URL` is correct and HA is running
- **"authentication failed"** — your `HA_TOKEN` is invalid or expired; create a new one

## JSON output

All commands support a `--json` flag for machine-readable output. The flag must come **before** the subcommand:

```bash
# Correct
ha --json light ls

# Incorrect — won't work
ha light ls --json
```

This is useful for piping to `jq` or other tools:

```bash
ha --json light ls | jq '.[].entity_id'
```
