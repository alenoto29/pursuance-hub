#!/usr/bin/env python3

import os
from pathlib import Path

from playwright.sync_api import sync_playwright


BASE_URL = os.environ.get("DISTRIBUTORI_URL", "http://127.0.0.1:8765")
OUTPUT = Path(__file__).parent / ".tmp"


def select_location(page, query: str, label: str) -> None:
    field = page.get_by_label("Comune o CAP")
    field.fill(query)
    option = page.get_by_role("option").filter(has_text=label)
    option.wait_for(state="visible")
    option.get_by_role("button").click()


def run() -> None:
    OUTPUT.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()

        desktop = browser.new_page(viewport={"width": 1280, "height": 900})
        desktop.goto(BASE_URL, wait_until="networkidle")
        select_location(desktop, "Milano", "Milano (MI)")
        assert desktop.get_by_role("heading", name="Milano (MI)").is_visible()
        assert desktop.get_by_text("UNARETI SPA", exact=True).count() == 2
        assert desktop.locator('a[href^="tel:"]').count() >= 2
        assert desktop.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        desktop.wait_for_timeout(400)
        desktop.screenshot(path=OUTPUT / "desktop-milano.png", full_page=True)

        mobile = browser.new_page(viewport={"width": 390, "height": 844})
        mobile.goto(BASE_URL, wait_until="networkidle")
        select_location(mobile, "20121", "Milano (MI)")
        assert mobile.get_by_role("heading", name="Milano (MI)").is_visible()
        assert mobile.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        mobile.wait_for_timeout(400)
        mobile.screenshot(path=OUTPUT / "mobile-milano.png", full_page=True)

        keyboard = browser.new_page(viewport={"width": 1024, "height": 768})
        keyboard.goto(BASE_URL, wait_until="networkidle")
        field = keyboard.get_by_label("Comune o CAP")
        field.fill("Roma")
        field.press("ArrowDown")
        field.press("Enter")
        assert keyboard.get_by_role("heading", name="Roma (RM)").is_visible()
        assert keyboard.locator('a[href="tel:800130336"]').is_visible()

        trapani = browser.new_page(viewport={"width": 1024, "height": 768})
        trapani.goto(BASE_URL, wait_until="networkidle")
        select_location(trapani, "trapani", "Trapani (TP)")
        assert trapani.get_by_role("heading", name="Trapani (TP)").is_visible()
        assert not trapani.locator(".dt-loader").is_visible()

        browser.close()
    print("Frontend checks passed")


if __name__ == "__main__":
    run()
