"""LinkedIn interaction module — search, connect, follow-up, engage."""

import time
import random
from urllib.parse import quote


class LinkedInModule:
    """Handles all LinkedIn interactions via Playwright."""

    def __init__(self, browser_manager, analytics_db, config: dict):
        self.browser = browser_manager
        self.db = analytics_db
        self.config = config
        self.page = browser_manager.get_page()

    def search_prospects(
        self,
        keywords: str,
        limit: int = 20
    ) -> list[dict]:
        search_url = (
            f"https://www.linkedin.com/search/results/people/"
            f"?keywords={quote(keywords)}&origin=GLOBAL_SEARCH_HEADER"
        )
        self.page.goto(search_url, timeout=30000)
        time.sleep(random.uniform(2, 4))

        prospects = []
        for _ in range(3):
            self.page.evaluate("window.scrollBy(0, 500)")
            time.sleep(random.uniform(1, 2))

        result_cards = self.page.query_selector_all(
            ".entity-result__item, .search-result__occluded-item"
        )
        for card in result_cards[:limit]:
            try:
                link_elem = card.query_selector("a.app-aware-link")
                name_elem = card.query_selector(".entity-result__title-text, .BFDOcjmnNxHPByaOQSQX")
                title_elem = card.query_selector(".entity-result__primary-subtitle, .subline-level-1")
                company_elem = card.query_selector(".entity-result__secondary-subtitle, .subline-level-2")
                url = link_elem.get_attribute("href") if link_elem else ""
                if url and "/in/" in url:
                    url = url.split("?")[0]
                prospects.append({
                    "url": url,
                    "name": name_elem.inner_text().strip() if name_elem else "",
                    "title": title_elem.inner_text().strip() if title_elem else "",
                    "company": company_elem.inner_text().strip() if company_elem else "",
                })
            except Exception:
                continue

        return prospects

    def send_connection_request(
        self,
        lead_id: int,
        prospect_url: str,
        message: str,
        delay_range: tuple[int, int] = (30, 90)
    ) -> bool:
        try:
            self.page.goto(prospect_url, timeout=30000)
            time.sleep(random.uniform(2, 4))

            connect_button = self.page.query_selector(
                "button[aria-label*='Connect'], button[aria-label*='connect']"
            )
            if not connect_button:
                more_btn = self.page.query_selector("button[aria-label*='More']")
                if more_btn:
                    more_btn.click()
                    time.sleep(1)
                    connect_button = self.page.query_selector(
                        "div[aria-label*='Connect'], div[role='menuitem']:has-text('Connect')"
                    )
                    if connect_button:
                        connect_button.click()
                        time.sleep(1)

            if not connect_button:
                self.db.log_activity(lead_id, "connection_request_failed", "Connect button not found")
                return False

            connect_button.click()
            time.sleep(1)

            add_note_btn = self.page.query_selector(
                "button[aria-label*='Add a note'], button:has-text('Add a note')"
            )
            if add_note_btn:
                add_note_btn.click()
                time.sleep(1)

            note_input = self.page.query_selector("textarea[name='message']")
            if note_input:
                truncated = message[:295]
                note_input.fill(truncated)

            send_btn = self.page.query_selector(
                "button[aria-label*='Send'], button:has-text('Send')"
            )
            if send_btn:
                send_btn.click()
                time.sleep(2)

            self.db.mark_connection_sent(lead_id)
            self.db.log_activity(lead_id, "connection_request", message[:200])
            return True

        except Exception as e:
            self.db.log_activity(lead_id, "connection_request_failed", str(e))
            return False
        finally:
            delay = random.uniform(*delay_range)
            time.sleep(delay)

    def check_connection_status(self, lead_id: int, prospect_url: str) -> str:
        try:
            self.page.goto(prospect_url, timeout=20000)
            time.sleep(random.uniform(2, 3))

            message_btn = self.page.query_selector(
                "button[aria-label*='Message'], button:has-text('Message')"
            )
            if message_btn:
                self.db.mark_connection_accepted(lead_id)
                return "accepted"

            connect_btn = self.page.query_selector("button[aria-label*='Connect']")
            if connect_btn:
                return "pending"

            return "unknown"

        except Exception:
            return "unknown"

    def send_follow_up(self, lead_id: int, message: str, delay_range: tuple[int, int] = (20, 60)) -> bool:
        try:
            self.page.goto("https://www.linkedin.com/messaging/", timeout=30000)
            time.sleep(random.uniform(2, 4))
            send_btn = self.page.query_selector("button[aria-label*='Send'], button:has-text('Send')")
            if send_btn:
                send_btn.click()
                time.sleep(random.uniform(*delay_range))
                self.db.log_activity(lead_id, "follow_up", message[:200])
                return True
            return False
        except Exception as e:
            self.db.log_activity(lead_id, "follow_up_failed", str(e))
            return False

    def engage_with_post(self, post_url: str, action: str = "like") -> bool:
        try:
            self.page.goto(post_url, timeout=30000)
            time.sleep(random.uniform(2, 4))

            if action == "like":
                like_btn = self.page.query_selector("button[aria-label*='Like'], button:has-text('Like')")
                if like_btn:
                    like_btn.click()
                    time.sleep(1)
                    return True
            return False
        except Exception:
            return False

    def scroll_feed(self, depth: int = 3):
        for _ in range(depth):
            self.page.evaluate("window.scrollBy(0, 800)")
            time.sleep(random.uniform(1.5, 3))