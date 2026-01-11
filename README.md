# Perfetto Trace Screenshot Renderer

A Python script that automatically renders Perfetto trace files as PNG screenshots using Playwright and the Perfetto UI.

## Features

- Renders any Perfetto trace file (JSON or .perfetto-trace format)
- High-resolution output (2560x1440 viewport by default)
- Captures only the trace canvas content (no UI chrome/sidebars)
- Automatically selects the largest canvas element when multiple exist
- Configurable viewport dimensions
- Adjustable wait time for complex traces
- Uses headless Chromium for automation
- Self-contained with automatic dependency installation via uv

## Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (for running the script)
- Playwright browsers (installed automatically on first run)

## Installation

1. Make the script executable:
```bash
chmod +x render_perfetto_trace.py
```

2. Install Playwright browsers (required on first use):
```bash
uv run --with playwright playwright install chromium
```

## Usage

### Basic usage

```bash
./render_perfetto_trace.py input_trace.json output_screenshot.png
```

### With custom dimensions

```bash
./render_perfetto_trace.py trace.json output.png --width 2560 --height 1440
```

### With longer wait time for complex traces

```bash
./render_perfetto_trace.py trace.json output.png --wait 10
```

## Options

- `trace_file` - Input Perfetto trace file (JSON or .perfetto-trace format)
- `output_file` - Output screenshot file (PNG format)
- `--width` - Viewport width in pixels (default: 2560, optional)
- `--height` - Viewport height in pixels (default: 1440, optional)
- `--wait` - Seconds to wait for trace to fully render (default: 5)

## Example

```bash
./render_perfetto_trace.py ~/executor_io_trace.json screenshot.png
```

This will:
1. Launch a headless Chromium browser
2. Open the Perfetto UI at ui.perfetto.dev
3. Load and render the trace file
4. Wait for rendering to complete
5. Capture a high-resolution screenshot of the trace track component
6. Save it as screenshot.png

## How it works

The script uses Playwright to:
1. Open the Perfetto UI in a headless browser at the specified viewport resolution
2. Locate the file input element
3. Upload the trace file
4. Wait for the canvas element to render
5. Locate all `.pf-virtual-overlay-canvas__content` elements
6. Select the largest element (typically the main trace content)
7. Capture a screenshot of only that element (no sidebars or UI chrome)

## Troubleshooting

**"Executable doesn't exist" error:**
Run `uv run --with playwright playwright install chromium` to install Playwright browsers.

**Timeout errors:**
Try increasing the wait time with `--wait 10` for larger traces.

**Blank screenshots:**
The default 5-second wait may not be enough for very large traces. Increase with `--wait`.
