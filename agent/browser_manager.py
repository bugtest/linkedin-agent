"""Playwright browser session manager with cookie-based LinkedIn authentication."""

import json
import os
from typing import Optional


class BrowserManager:
    """Manages a Playwright browser lifecycle with LinkedIn session cookies."""

    def __init__(
        self,
        cookies_path: str = "./data/cookies.json",
        headless: bool = True,
        user_agent: Optional[str] = None
    ):
        self.cookies_path = cookies_path
        self.headless = headless
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def load_cookies(self) -> list[dict]:
        if not os.path.exists(self.cookies_path):
            raise FileNotFoundError(
                f"Cookies file not found at {self.cookies_path}. "
                "Export your LinkedIn session cookies to this path. See README."
            )
        with open(self.cookies_path, "r") as f:
            cookies = json.load(f)
        cookie_names = {c.get("name") for c in cookies}
        if "li_at" not in cookie_names:
            raise ValueError("Missing required 'li_at' cookie in cookies file.")
        return cookies

    def launch(self):
        from playwright.sync_api import sync_playwright

        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.context = self.browser.new_context(
            user_agent=self.user_agent,
            locale="en-US",
            timezone_id="America/New_York"
        )
        cookies = self.load_cookies()
        self.context.add_cookies(cookies)
        self.page = self.context.new_page()

    def is_linkedin_authenticated(self) -> bool:
        if not self.page:
            return False
        try:
            self.page.goto("https://www.linkedin.com/mynetwork/", timeout=15000)
            return "mynetwork" in self.page.url or "feed" in self.page.url
        except Exception:
            return False

    def new_page(self):
        if not self.context:
            raise RuntimeError("Browser not launched. Call launch() first.")
        return self.context.new_page()

    def close(self):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        self.browser = None
        self.playwright = None
        self.context = None
        self.page = None

    def save_cookies(self):
        if not self.context:
            return
        cookies = self.context.cookies()
        with open(self.cookies_path, "w") as f:
            json.dump(cookies, f, indent=2)

    def get_page(self):
        if not self.page:
            raise RuntimeError("Browser not launched. Call launch() first.")
        return self.page
