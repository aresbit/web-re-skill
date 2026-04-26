#!/usr/bin/env python3
"""
Generate browser environment restoration template for Node.js.

Usage:
    python env-template.py --url https://example.com --time 1712345678000
    python env-template.py --url https://tv.cctv.com/...shtml --output ./env-shim.js
"""

import argparse
import json
from datetime import datetime


def generate_jsdom_shim(url: str, fixed_time: int | None = None) -> str:
    """Generate a jsdom-based browser environment shim template."""
    if fixed_time is None:
        fixed_time = int(datetime.now().timestamp() * 1000)

    from urllib.parse import urlparse
    parsed = urlparse(url)
    origin = f"{parsed.scheme}://{parsed.netloc}"

    return f'''/**
 * Browser Environment Shim
 * Generated from: {url}
 * Fixed time: {fixed_time} ({datetime.fromtimestamp(fixed_time / 1000)})
 *
 * INSTRUCTIONS:
 * 1. npm install jsdom
 * 2. Fill in BROWSER_FIELDS with values captured from real browser
 * 3. Add mock responses for XHR/fetch under NETWORK_MOCKS
 * 4. Run: node this-file.js
 */

const {{ JSDOM }} = require("jsdom");

// ===== Configure from browser capture =====

const BROWSER_FIELDS = {{
    pageHref: "{url}",
    workerHref: "blob:https://example.com/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    location: {{
        href: "{url}",
        origin: "{origin}",
        protocol: "{parsed.scheme}:",
        host: "{parsed.netloc}",
        hostname: "{parsed.netloc}",
        port: "",
        pathname: "{parsed.pathname}",
        search: "",
        hash: "",
    }},
    userAgent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    fixedTime: {fixed_time},
    mediaTagID: "",  // Fill from DOM
}};

// ===== jsdom setup =====

const dom = new JSDOM("<!DOCTYPE html><html><body></body></html>", {{
    url: BROWSER_FIELDS.location.href,
    referrer: BROWSER_FIELDS.location.href,
    contentType: "text/html",
    pretendToBeVisual: true,
    runScripts: "dangerously",
    resources: "usable",
}});

global.window = dom.window;
global.document = dom.window.document;
global.navigator = dom.window.navigator;
global.location = dom.window.location;
global.self = dom.window;

// ===== Time shim =====

Date.now = () => BROWSER_FIELDS.fixedTime;
global.performance = {{ now: () => 0 }};

// ===== PostMessage capture (from browser) =====

// Capture main-thread to worker messages here:
// const MESSAGE_SEQUENCE = [
//   {{ ordinal: 0, type: "init", data: {{ ... }} }},
//   {{ ordinal: 1, type: "media", data: {{ ... }} }},
// ];

// ===== Network mock =====

// Fill in mock responses for XHR/fetch requests observed from browser:
// const NETWORK_MOCKS = {{
//   "/api/config": {{ ... }},
// }};

// Mock XMLHttpRequest
global.XMLHttpRequest = class MockXHR {{
    open(method, url) {{ this.url = url; }}
    send(data) {{
        this.readyState = 4;
        this.status = 200;
        this.responseText = JSON.stringify({{}});  // Replace with mock data
        if (this.onreadystatechange) this.onreadystatechange();
        if (this.onload) this.onload();
    }}
}};

// Mock fetch
global.fetch = async (url) => ({{
    ok: true,
    status: 200,
    json: async () => ({{}}),
    text: async () => "",
}});

// ===== Entry point: call the decrypt function =====

console.log("Environment ready. Import and call your decrypt function here.");
console.log("Browser fields:", JSON.stringify(BROWSER_FIELDS, null, 2));
'''


def main():
    parser = argparse.ArgumentParser(
        description="Generate Node.js browser environment shim template"
    )
    parser.add_argument("--url", required=True, help="Target page URL")
    parser.add_argument("--time", type=int, help="Fixed timestamp (ms)")
    parser.add_argument("--output", "-o", help="Output file path (default: stdout)")
    args = parser.parse_args()

    code = generate_jsdom_shim(args.url, args.time)

    if args.output:
        with open(args.output, "w") as f:
            f.write(code)
        print(f"Written to {args.output}")
    else:
        print(code)


if __name__ == "__main__":
    main()
