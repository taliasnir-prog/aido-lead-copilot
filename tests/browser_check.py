"""Optional local browser acceptance check. No API key, paid calls or real data.

Requires Playwright and an installed Chromium. Set BROWSER_EXECUTABLE if needed.
Run from repository root: python -m tests.browser_check.
"""
import json
import os
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from app.db import Store
from app.main import ChatService, make_server


def main():
    with tempfile.TemporaryDirectory() as tmp:
        server = make_server(ChatService(Store(Path(tmp) / "qa.sqlite3")), 0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                options = {"headless": True}
                if os.getenv("BROWSER_EXECUTABLE"):
                    options["executable_path"] = os.environ["BROWSER_EXECUTABLE"]
                browser = p.chromium.launch(**options)
                for width, height in ((1440, 900), (390, 844), (320, 720)):
                    page = browser.new_page(viewport={"width": width, "height": height})
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(f"http://127.0.0.1:{server.server_port}/")
                    expect(page.locator("#total")).to_have_text("4")
                    assert page.locator("html").get_attribute("dir") == "rtl"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    if width <= 720:
                        expect(page.locator(".metric-icon")).to_be_hidden()
                    for index, fact in ((0, "3"), (1, "L001"), (2, "Meta")):
                        page.locator("[data-q]").nth(index).click()
                        expect(page.locator(".message.assistant .tool")).to_have_count(1)
                        expect(page.locator(".message.assistant").last).to_contain_text(fact)
                        page.reload()
                        expect(page.locator(".message")).to_have_count(2)
                        page.locator("#new-chat").click()
                        expect(page.locator(".message")).to_have_count(0)
                    # Local fixture tests display logic, not LLM evaluation.
                    page.route("**/api/chat", lambda route: route.fulfill(
                        status=200, content_type="application/json", body=json.dumps({
                            "answer": "**4** leads. **<img src=x onerror=alert(1)>**", "tools": []})))
                    page.locator("#question").fill("QA rendering")
                    page.locator("#send").click()
                    expect(page.locator(".message.assistant strong")).to_have_count(2)
                    expect(page.locator(".message.assistant strong").first).to_have_text("4")
                    expect(page.locator(".message.assistant img")).to_have_count(0)
                    expect(page.locator(".message.assistant strong").last).to_have_text("<img src=x onerror=alert(1)>")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    assert not errors, errors
                    print(f"PASS {width}x{height}: RTL, prompts, history, reset, safe formatting, no overflow or JS errors")
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    main()
