#!/usr/bin/env python3
"""Render repository social-preview.html to the exact GitHub social-card size."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=1)
    page.goto((root / "assets" / "social-preview.html").as_uri())
    page.screenshot(path=str(root / "assets" / "social-preview.png"))
    browser.close()
