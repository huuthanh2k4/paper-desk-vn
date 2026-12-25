#!/usr/bin/env python3
"""Chụp ảnh màn hình Paper Desk đang chạy (desktop + mobile)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".tools" / "pw"))

from playwright.sync_api import sync_playwright  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8765/")
    ap.add_argument("--out-dir", default=str(ROOT / "screenshots"))
    ap.add_argument("--tag", default="run")
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)
        page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
        page.goto(args.url, wait_until="networkidle")
        page.wait_for_timeout(1200)
        page.screenshot(path=str(out / f"desktop_{args.tag}.png"), full_page=True)
        text = page.evaluate(
            """() => ({
                session: document.getElementById('sessionText')?.textContent,
                nav: document.getElementById('navValue')?.textContent,
                pnl: document.getElementById('pnlValue')?.textContent,
                token: document.getElementById('tokenStatus')?.textContent,
                tokenBalance: document.getElementById('tokenBalance')?.textContent,
                price: document.getElementById('symbolPrice')?.textContent,
                positions: document.getElementById('positionCount')?.textContent,
            })"""
        )
        page.close()

        mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True)
        mobile.goto(args.url, wait_until="networkidle")
        mobile.wait_for_timeout(1000)
        mobile.screenshot(path=str(out / f"mobile_{args.tag}.png"), full_page=True)
        mobile.close()
        browser.close()

    print({"text": text, "console_errors": errors, "files": [f"desktop_{args.tag}.png", f"mobile_{args.tag}.png"]})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
