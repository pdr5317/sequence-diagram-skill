#!/usr/bin/env python3
"""Render sequencediagram.org source into PNG/SVG via its client-side JS API.

sequencediagram.org has no REST API -- all parsing and drawing happens in the
browser. The only programmatic surface is:

    SEQ.api.generatePngDataUrl(source, callback)
    SEQ.api.generateSvgDataUrl(source, callback)

Both are async and callback-based, so this script loads the page in headless
Chromium and wraps each call in a Promise. One browser launch handles every
input file, which is why batch mode is much faster than repeated invocations.
"""

from __future__ import annotations

import argparse
import base64
import sys
import urllib.parse
from pathlib import Path

DEFAULT_BASE_URL = "https://sequencediagram.org"

# Wrap the callback-style API in a Promise; Playwright awaits it automatically.
_RENDER_JS = """
([source, fmt, timeoutMs]) => new Promise((resolve, reject) => {
    const fn = fmt === 'svg' ? SEQ.api.generateSvgDataUrl : SEQ.api.generatePngDataUrl;
    if (typeof fn !== 'function') {
        reject(new Error('SEQ.api.' + fmt + ' generator is not available on this page'));
        return;
    }
    const timer = setTimeout(
        () => reject(new Error('render timed out after ' + timeoutMs + 'ms')),
        timeoutMs
    );
    try {
        fn(source, (dataUrl) => {
            clearTimeout(timer);
            if (!dataUrl) reject(new Error('generator returned an empty result'));
            else resolve(dataUrl);
        });
    } catch (err) {
        clearTimeout(timer);
        reject(err);
    }
})
"""


def decode_data_url(data_url: str) -> bytes:
    """Turn a data: URL into raw bytes (base64 and percent-encoded forms)."""
    if not data_url.startswith("data:"):
        raise ValueError(f"expected a data: URL, got {data_url[:40]!r}")
    header, _, payload = data_url.partition(",")
    if not payload:
        raise ValueError("data: URL has no payload")
    if ";base64" in header:
        return base64.b64decode(payload)
    return urllib.parse.unquote(payload).encode("utf-8")


def read_source(spec: str) -> str:
    if spec == "-":
        return sys.stdin.read()
    return Path(spec).read_text(encoding="utf-8")


def render_all(jobs, base_url: str, timeout_ms: int, verbose: bool):
    """jobs: list of (source_text, output_path, fmt). Returns list of written paths."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit(
            "playwright is not installed. Run:\n"
            "  pip install playwright\n"
            "  playwright install chromium"
        )

    written = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        try:
            page.goto(base_url, wait_until="domcontentloaded", timeout=timeout_ms)
            # all.min.js defines SEQ asynchronously; wait for the API, not just load.
            page.wait_for_function(
                "() => window.SEQ && window.SEQ.api "
                "&& typeof window.SEQ.api.generatePngDataUrl === 'function'",
                timeout=timeout_ms,
            )
            for source, out_path, fmt in jobs:
                if verbose:
                    print(f"  rendering {out_path.name} ({fmt}) ...", file=sys.stderr)
                data_url = page.evaluate(_RENDER_JS, [source, fmt, timeout_ms])
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(decode_data_url(data_url))
                written.append(out_path)
        finally:
            browser.close()
        if errors and verbose:
            print(f"  (page errors: {errors})", file=sys.stderr)
    return written


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Render sequencediagram.org source to PNG/SVG.",
        epilog="Example: render.py flow.txt -f both -o diagrams/flow",
    )
    ap.add_argument("sources", nargs="+",
                    help="source file(s), or - for stdin")
    ap.add_argument("-o", "--out",
                    help="output path WITHOUT extension (single source only)")
    ap.add_argument("-d", "--outdir", default=".",
                    help="output directory for batch mode (default: cwd)")
    ap.add_argument("-f", "--format", choices=["png", "svg", "both"], default="png")
    ap.add_argument("--base-url", default=DEFAULT_BASE_URL,
                    help="override for a self-hosted/Docker on-prem instance")
    ap.add_argument("--timeout", type=int, default=45000, help="milliseconds")
    ap.add_argument("-q", "--quiet", action="store_true")
    args = ap.parse_args()

    if args.out and len(args.sources) > 1:
        ap.error("--out works with a single source; use --outdir for batch mode")

    formats = ["png", "svg"] if args.format == "both" else [args.format]
    verbose = not args.quiet

    jobs = []
    for spec in args.sources:
        source = read_source(spec)
        if not source.strip():
            ap.error(f"source {spec!r} is empty")
        if args.out:
            stem = Path(args.out)
        else:
            name = "diagram" if spec == "-" else Path(spec).stem
            stem = Path(args.outdir) / name
        for fmt in formats:
            jobs.append((source, stem.with_suffix(f".{fmt}"), fmt))

    written = render_all(jobs, args.base_url, args.timeout, verbose)
    for path in written:
        size = path.stat().st_size
        print(f"{path}  ({size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
