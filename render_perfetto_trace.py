#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright"]
# ///

"""
Render a Perfetto trace file as a screenshot.

This script uses Playwright to automate loading a trace file into Perfetto UI
and capturing a screenshot of the rendered trace.
"""

import argparse
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


def render_trace_screenshot(
    trace_path: Path,
    output_path: Path,
    width: int = 2560,
    height: int = 1440,
    wait_seconds: int = 5,
) -> None:
    """
    Render a Perfetto trace file as a screenshot.

    Args:
        trace_path: Path to the input trace file (.json or .perfetto-trace)
        output_path: Path for the output screenshot (.png)
        width: Screenshot width in pixels
        height: Screenshot height in pixels
        wait_seconds: Seconds to wait for trace to fully render
    """
    if not trace_path.exists():
        raise FileNotFoundError(f"Trace file not found: {trace_path}")

    print(f"Loading trace: {trace_path}")
    print(f"Output will be saved to: {output_path}")

    with sync_playwright() as p:
        # Launch browser in headless mode
        print("Launching browser...")
        browser = p.chromium.launch(headless=True)

        # Create a new page with specified dimensions
        page = browser.new_page(viewport={"width": width, "height": height})

        try:
            # Navigate to Perfetto UI
            print("Opening Perfetto UI...")
            page.goto("https://ui.perfetto.dev", wait_until="domcontentloaded", timeout=30000)

            # Wait for the page to initialize
            print("Waiting for page to initialize...")
            page.wait_for_timeout(3000)

            # Upload the trace file
            print("Uploading trace file...")
            # Find the file input element (it exists but may be hidden)
            file_input = page.query_selector('input[type="file"]')

            if file_input:
                # Directly set the files on the input element
                file_input.set_input_files(str(trace_path.absolute()))
            else:
                # Fallback: try to trigger file chooser via drag-and-drop simulation
                print("Using alternative upload method...")
                # Read trace data
                with open(trace_path, 'rb') as f:
                    trace_data = f.read()

                # Use JavaScript to simulate file upload
                page.evaluate("""
                    (data) => {
                        const file = new File([new Uint8Array(data)], 'trace.json', {
                            type: 'application/json'
                        });
                        const dataTransfer = new DataTransfer();
                        dataTransfer.items.add(file);
                        const input = document.querySelector('input[type="file"]');
                        if (input) {
                            input.files = dataTransfer.files;
                            input.dispatchEvent(new Event('change', { bubbles: true }));
                        }
                    }
                """, list(trace_data))

            # Wait for the trace to load and render
            print(f"Waiting for trace to render ({wait_seconds} seconds)...")

            # Wait for canvas to appear (indicates trace is being rendered)
            page.wait_for_selector("canvas", timeout=30000)

            # Additional wait to ensure everything is rendered
            page.wait_for_timeout(wait_seconds * 1000)

            # Find the canvas content component to screenshot
            print("Locating canvas content component...")
            canvas_content_selector = ".pf-virtual-overlay-canvas__content"

            # Get all matching elements (there may be multiple)
            canvas_elements = page.query_selector_all(canvas_content_selector)

            # Take the screenshot
            print("Capturing screenshot...")
            if canvas_elements:
                print(f"Found {len(canvas_elements)} canvas content element(s)")

                # Try to find the largest one (likely the main track area)
                largest_element = None
                largest_area = 0

                for i, element in enumerate(canvas_elements):
                    box = element.bounding_box()
                    if box:
                        area = box['width'] * box['height']
                        print(f"  Element {i}: {box['width']:.0f}x{box['height']:.0f} (area: {area:.0f})")
                        if area > largest_area:
                            largest_area = area
                            largest_element = element

                if largest_element:
                    largest_element.screenshot(path=str(output_path))
                    print(f"✓ Screenshot of canvas content saved to: {output_path}")
                else:
                    canvas_elements[0].screenshot(path=str(output_path))
                    print(f"✓ Screenshot of first canvas content element saved to: {output_path}")
            else:
                # Fallback to full page if element not found
                print("Warning: Canvas content component not found, capturing full page instead")
                page.screenshot(path=str(output_path), full_page=False)
                print(f"✓ Screenshot saved to: {output_path}")

        except PlaywrightTimeout as e:
            print(f"Error: Timeout while rendering trace - {e}", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        finally:
            browser.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render a Perfetto trace file as a screenshot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  %(prog)s trace.json screenshot.png

  # Custom dimensions and wait time
  %(prog)s trace.json screenshot.png --width 2560 --height 1440 --wait 10
        """,
    )

    parser.add_argument(
        "trace_file",
        type=Path,
        help="Input Perfetto trace file (.json or .perfetto-trace)",
    )

    parser.add_argument(
        "output_file",
        type=Path,
        help="Output screenshot file (.png)",
    )

    parser.add_argument(
        "--width",
        type=int,
        default=2560,
        help="Viewport width in pixels (default: 2560)",
    )

    parser.add_argument(
        "--height",
        type=int,
        default=1440,
        help="Viewport height in pixels (default: 1440)",
    )

    parser.add_argument(
        "--wait",
        type=int,
        default=5,
        help="Seconds to wait for trace to fully render (default: 5)",
    )

    args = parser.parse_args()

    # Validate output file extension
    if args.output_file.suffix.lower() not in [".png"]:
        print("Warning: Output file should have .png extension", file=sys.stderr)

    render_trace_screenshot(
        trace_path=args.trace_file,
        output_path=args.output_file,
        width=args.width,
        height=args.height,
        wait_seconds=args.wait,
    )


if __name__ == "__main__":
    main()
