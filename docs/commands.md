# Commands

## Global options

### `--json`

Output results as JSON instead of formatted tables/text. Must be placed **before** the subcommand:

```bash
ha --json light ls
ha --json raw light turn_on '{"entity_id": "light.bedroom"}'
```

## `ha light`

Control lights in your Home Assistant instance.

### `ha light ls [FILTER]`

List all lights, optionally filtered by a substring match on entity ID or friendly name.

```bash
# List all lights
ha light ls

# Filter by name
ha light ls bedroom
```

**Arguments:**

| Argument | Required | Description |
|----------|----------|-------------|
| `FILTER` | No | Substring filter on entity_id or friendly_name |

### `ha light get ENTITY_ID`

Show detailed state and attributes for a specific light.

```bash
ha light get light.bedroom
```

**Output includes:** state, brightness, color mode, color temperature, friendly name, and all other HA attributes.

**Arguments:**

| Argument    | Required | Description |
|-------------|----------|-------------|
| `ENTITY_ID` | Yes | Full entity ID, e.g. `light.bedroom` |

### `ha light on ENTITY_ID [OPTIONS]`

Turn on a light with optional brightness, color, and transition settings.

```bash
# Simple on
ha light on light.bedroom

# Set brightness (0-255)
ha light on light.bedroom -b 128

# Set hue/saturation color
ha light on light.bedroom --hs 300,80

# Set color temperature in Kelvin
ha light on light.bedroom --kelvin 3000

# Fade on over 2 seconds
ha light on light.bedroom -b 200 --transition 2
```

!!! warning "TRADFRI hardware limitation"
    IKEA TRADFRI bulbs cannot handle brightness + color/color_temp + transition simultaneously. If you need all three, make separate calls — one for color and one for brightness with transition.

**Arguments:**

| Argument    | Required | Description |
|-------------|----------|-------------|
| `ENTITY_ID` | Yes | Full entity ID, e.g. `light.bedroom` |

**Options:**

| Option | Short | Description |
|--------|-------|-------------|
| `--hs HUE,SAT` | | Hue (0-360) and saturation (0-100), comma-separated |
| `--brightness N` | `-b` | Brightness level, 0-255 |
| `--kelvin N` | | Color temperature in Kelvin |
| `--transition N` | | Transition time in seconds |

!!! note "Prefer `hs_color` for TRADFRI"
    When setting colors on IKEA TRADFRI bulbs, `--hs` (hue/saturation) is the most reliable color mode. The `xy_color` mode used by some integrations can be unreliable with these bulbs.

### `ha light off ENTITY_ID [OPTIONS]`

Turn off a light with an optional transition.

```bash
# Simple off
ha light off light.bedroom

# Fade off over 3 seconds
ha light off light.bedroom --transition 3
```

**Arguments:**

| Argument    | Required | Description |
|-------------|----------|-------------|
| `ENTITY_ID` | Yes | Full entity ID, e.g. `light.bedroom` |

**Options:**

| Option | Description |
|--------|-------------|
| `--transition N` | Transition time in seconds |

## `ha raw DOMAIN SERVICE [DATA]`

Call any Home Assistant service directly. This is the escape hatch for services that don't have a dedicated subcommand yet.

```bash
# Turn on a switch
ha raw switch turn_on '{"entity_id": "switch.garage_door"}'

# Set HVAC mode
ha raw climate set_hvac_mode '{"entity_id": "climate.thermostat", "hvac_mode": "heat"}'

# Call with no data
ha raw automation trigger
```

**Arguments:**

| Argument  | Required | Description |
|-----------|----------|-------------|
| `DOMAIN`  | Yes | Service domain, e.g. `light`, `switch`, `climate` |
| `SERVICE` | Yes | Service name, e.g. `turn_on`, `set_hvac_mode` |
| `DATA`    | No | JSON string with service data |
