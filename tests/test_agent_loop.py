import pytest
from unittest.mock import MagicMock
from datetime import datetime

def test_daily_budget_respected():
    from agent.agent_loop import AgentLoop
    db = MagicMock()
    db.get_stats.return_value = {"total_leads": 50, "pending": 50, "accepted": 0, "rejected": 0, "acceptance_rate": 0}
    today = datetime.now().date().isoformat()
    db.get_daily_volume.return_value = [{"date": today, "count": 50}]
    config = {"outreach": {"daily_request_cap": 50}}
    loop = AgentLoop.__new__(AgentLoop)
    loop.db = db
    loop.config = config
    loop.outreach_config = config.get("outreach", {})
    assert loop._daily_budget_exceeded() == True