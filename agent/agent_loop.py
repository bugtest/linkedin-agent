"""Core agent loop — orchestrates scheduling, pacing, and all modules."""

import time
import random
import threading
from datetime import datetime
from typing import Optional

from agent.linkedin_module import LinkedInModule
from agent.llm_engine import LLMEngine
from agent.templates import TemplateEngine
from agent.research_module import ResearchModule


class AgentLoop:
    """
    Orchestrates the LinkedIn agent's main workflow:
    - Wake on schedule
    - Find new leads via LinkedIn search
    - Personalize and send connection requests
    - Follow up on accepted connections
    - Poll for connection status updates
    """

    def __init__(
        self,
        browser_manager,
        analytics_db,
        llm_engine: LLMEngine,
        template_engine: TemplateEngine,
        research_module: ResearchModule,
        config: dict
    ):
        self.browser = browser_manager
        self.db = analytics_db
        self.llm = llm_engine
        self.templates = template_engine
        self.research = research_module
        self.config = config

        self.outreach_config = config.get("outreach", {})
        self.follow_up_config = config.get("follow_up", {})
        self.targeting_config = config.get("targeting", {})

        self._running = False
        self._thread: Optional[threading.Thread] = None

    def build_search_query(self) -> str:
        industry = self.targeting_config.get("industry", "")
        function = self.targeting_config.get("function", "")
        geography = self.targeting_config.get("geography", "")

        parts = []
        if industry:
            parts.append(industry)
        if function:
            parts.append(function)
        if geography and geography != "Global":
            parts.append(geography)

        return " ".join(parts)

    def _daily_budget_exceeded(self) -> bool:
        today = datetime.now().date().isoformat()
        daily = self.db.get_daily_volume(days=1)
        today_count = 0
        for row in daily:
            if row.get("date") == today:
                today_count = row.get("count", 0)
                break
        return today_count >= self.outreach_config.get("daily_request_cap", 50)

    def run_outreach_cycle(self, num_prospects: int = 10) -> dict:
        if self._daily_budget_exceeded():
            return {"status": "budget_exceeded", "sent": 0}

        if not self.browser.is_linkedin_authenticated():
            return {"status": "auth_failed", "sent": 0}

        li_module = LinkedInModule(self.browser, self.db, self.config)

        query = self.build_search_query()
        prospects = li_module.search_prospects(query, limit=num_prospects)

        sent_count = 0
        for prospect in prospects:
            if self._daily_budget_exceeded():
                break

            existing = self.db.get_lead_by_url(prospect["url"])
            if existing and existing["connection_sent"]:
                continue

            lead_id = self.db.add_lead(
                prospect["url"],
                prospect["name"],
                prospect["title"],
                prospect["company"]
            )

            template = self.templates.get_random_connection_request()
            variables = {
                "first_name": prospect["name"].split()[0] if prospect["name"] else "there",
                "company": prospect["company"],
                "title": prospect["title"],
                "your_name": self.config.get("user", {}).get("name", "")
            }
            message = self.llm.personalize(template, variables)

            delay_min = self.outreach_config.get("delay_between_requests_min", 30)
            delay_max = self.outreach_config.get("delay_between_requests_max", 90)
            success = li_module.send_connection_request(
                lead_id, prospect["url"], message,
                delay_range=(delay_min, delay_max)
            )
            if success:
                sent_count += 1

        return {"status": "ok", "sent": sent_count, "found": len(prospects)}

    def run_follow_up_cycle(self) -> dict:
        if not self.browser.is_linkedin_authenticated():
            return {"status": "auth_failed", "sent": 0}

        li_module = LinkedInModule(self.browser, self.db, self.config)
        sent_count = 0

        stage1_leads = self.db.get_pending_follow_ups(
            stage=1,
            days_after_acceptance=self.follow_up_config.get("stage_1_days", 3)
        )
        for lead in stage1_leads:
            template = self.templates.get_follow_up(1)
            message = self.llm.personalize(template, {
                "first_name": lead["name"].split()[0] if lead["name"] else "there",
                "company": lead["company"],
                "your_name": self.config.get("user", {}).get("name", "")
            })
            success = li_module.send_follow_up(lead["id"], message)
            if success:
                self.db.mark_follow_up_sent(lead["id"], 1)
                sent_count += 1

        stage2_leads = self.db.get_pending_follow_ups(
            stage=2,
            days_after_acceptance=self.follow_up_config.get("stage_2_days", 7)
        )
        for lead in stage2_leads:
            template = self.templates.get_follow_up(2)
            message = self.llm.personalize(template, {
                "first_name": lead["name"].split()[0] if lead["name"] else "there",
                "company": lead["company"],
                "your_name": self.config.get("user", {}).get("name", "")
            })
            success = li_module.send_follow_up(lead["id"], message)
            if success:
                self.db.mark_follow_up_sent(lead["id"], 2)
                sent_count += 1

        return {"status": "ok", "sent": sent_count}

    def run_status_poll_cycle(self) -> dict:
        if not self.browser.is_linkedin_authenticated():
            return {"status": "auth_failed"}

        pending_leads = self.db.get_recent_leads(limit=100, status="pending")
        li_module = LinkedInModule(self.browser, self.db, self.config)
        accepted_count = 0

        for lead in pending_leads:
            status = li_module.check_connection_status(lead["id"], lead["linkedin_url"])
            if status == "accepted":
                self.db.mark_connection_accepted(lead["id"])
                self.db.log_activity(lead["id"], "connection_accepted", "Status poll found acceptance")
                accepted_count += 1
            time.sleep(random.uniform(5, 15))

        return {"status": "ok", "checked": len(pending_leads), "accepted": accepted_count}

    def start(self, interval_minutes: int = 60):
        self._running = True

        def _loop():
            while self._running:
                try:
                    self.run_outreach_cycle(num_prospects=10)
                    self.run_status_poll_cycle()
                    self.run_follow_up_cycle()
                except Exception as e:
                    print(f"Agent loop error: {e}")
                for _ in range(interval_minutes * 60):
                    if not self._running:
                        break
                    time.sleep(1)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)

    def run_once(self):
        result_outreach = self.run_outreach_cycle(num_prospects=10)
        result_status = self.run_status_poll_cycle()
        result_followup = self.run_follow_up_cycle()
        return {
            "outreach": result_outreach,
            "status": result_status,
            "follow_up": result_followup
        }