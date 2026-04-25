"""Main entry point for the LinkedIn Networking Agent."""

import os
import sys
import argparse
import threading
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from agent.config import load_config
from agent.analytics_db import AnalyticsDB
from agent.browser_manager import BrowserManager
from agent.llm_engine import LLMEngine
from agent.templates import TemplateEngine
from agent.research_module import ResearchModule
from agent.agent_loop import AgentLoop
from agent.dashboard import run_dashboard


def parse_args():
    parser = argparse.ArgumentParser(description="LinkedIn Networking Agent")
    parser.add_argument("--config", default="./config.yaml", help="Path to config.yaml")
    parser.add_argument("--mode", choices=["full", "outreach-only", "follow-up-only", "research-only", "dashboard-only"], default="full")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    parser.add_argument("--no-browser", action="store_true", help="Skip browser launch (for testing)")
    return parser.parse_args()


def main():
    args = parse_args()

    config_path = os.environ.get("CONFIG_PATH", args.config)
    config = load_config(config_path)

    db_path = config.get("paths", {}).get("db", "./data/linkedin_agent.db")
    db = AnalyticsDB(db_path)

    print(f"[Agent] Starting LinkedIn Agent — mode: {args.mode}")

    if args.mode == "dashboard-only":
        print("[Dashboard] Starting web dashboard...")
        host = config.get("dashboard", {}).get("host", "127.0.0.1")
        port = config.get("dashboard", {}).get("port", 5000)
        run_dashboard(db, host=host, port=port)
        return

    cookies_path = config.get("paths", {}).get("cookies", "./data/cookies.json")
    browser = BrowserManager(cookies_path=cookies_path, headless=args.headless or False)

    if not args.no_browser:
        print("[Browser] Launching LinkedIn session...")
        try:
            browser.launch()
            if not browser.is_linkedin_authenticated():
                print("[Auth] WARNING: LinkedIn session does not appear authenticated. Check cookies.")
        except FileNotFoundError as e:
            print(f"[Auth] ERROR: {e}")
            print("[Auth] Please export your LinkedIn session cookies. See README.")
            sys.exit(1)

    llm_config = config.get("llm", {})
    llm = LLMEngine(
        provider=llm_config.get("provider", "openai"),
        model=llm_config.get("model", "gpt-4"),
        api_key=llm_config.get("api_key", "")
    )

    templates_dir = config.get("paths", {}).get("templates", "./templates")
    templates = TemplateEngine(templates_dir=templates_dir)

    outputs_dir = config.get("paths", {}).get("outputs", "./outputs")
    research = ResearchModule(llm_engine=llm, analytics_db=db, outputs_dir=outputs_dir)

    def make_agent_loop():
        return AgentLoop(
            browser_manager=browser,
            analytics_db=db,
            llm_engine=llm,
            template_engine=templates,
            research_module=research,
            config=config
        )

    if args.mode in ("full", "outreach-only"):
        agent_loop = make_agent_loop()
        print("[Agent] Running outreach cycle...")
        result = agent_loop.run_outreach_cycle(num_prospects=10)
        print(f"[Agent] Outreach cycle complete: {result}")

    if args.mode in ("full", "follow-up-only"):
        agent_loop = make_agent_loop()
        print("[Agent] Running follow-up cycle...")
        result = agent_loop.run_follow_up_cycle()
        print(f"[Agent] Follow-up cycle complete: {result}")

    if args.mode in ("full", "status-poll"):
        agent_loop = make_agent_loop()
        print("[Agent] Running status poll...")
        result = agent_loop.run_status_poll_cycle()
        print(f"[Agent] Status poll complete: {result}")

    if args.mode == "research-only":
        topics = config.get("targeting", {}).get("industry", "").split("/")
        print(f"[Research] Running research on: {topics}")
        result = research.run_full_research(topics)
        print(f"[Research] Complete: {result}")

    if args.mode == "full":
        dashboard_host = config.get("dashboard", {}).get("host", "127.0.0.1")
        dashboard_port = config.get("dashboard", {}).get("port", 5000)

        dashboard_thread = threading.Thread(
            target=run_dashboard,
            args=(db, dashboard_host, dashboard_port),
            daemon=True
        )
        dashboard_thread.start()
        print(f"[Dashboard] Available at http://{dashboard_host}:{dashboard_port}")

        agent_loop = make_agent_loop()
        print("[Agent] Starting background agent loop (Ctrl+C to stop)...")
        agent_loop.start(interval_minutes=60)

        try:
            while True:
                import time
                time.sleep(10)
                signal = db.get_agent_state("control_signal")
                if signal == "pause":
                    agent_loop.stop()
                    print("[Agent] Paused.")
                    db.set_agent_state("control_signal", "")
                elif signal == "resume":
                    agent_loop.start(interval_minutes=60)
                    print("[Agent] Resumed.")
                    db.set_agent_state("control_signal", "")
        except KeyboardInterrupt:
            print("\n[Agent] Shutting down...")
            agent_loop.stop()
            browser.close()
            sys.exit(0)

    browser.close()
    print("[Agent] Done.")


if __name__ == "__main__":
    main()