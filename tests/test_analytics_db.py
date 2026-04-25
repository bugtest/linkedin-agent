import pytest
import os
import tempfile
from agent.analytics_db import AnalyticsDB

@pytest.fixture
def db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield AnalyticsDB(path)
    os.unlink(path)

def test_add_lead(db):
    lead_id = db.add_lead("https://www.linkedin.com/in/john-doe", "John Doe", "Founder", "Acme Corp")
    assert lead_id > 0
    lead = db.get_lead(lead_id)
    assert lead["name"] == "John Doe"
    assert lead["status"] == "new"

def test_duplicate_lead_returns_existing(db):
    url = "https://www.linkedin.com/in/john-doe"
    id1 = db.add_lead(url, "John Doe", "Founder", "Acme Corp")
    id2 = db.add_lead(url, "John Doe", "Founder", "Acme Corp")
    assert id1 == id2

def test_update_lead_status(db):
    lead_id = db.add_lead("https://www.linkedin.com/in/jane-doe", "Jane Doe", "CEO", "Beta Inc")
    db.update_lead_status(lead_id, "pending")
    lead = db.get_lead(lead_id)
    assert lead["status"] == "pending"

def test_log_activity(db):
    lead_id = db.add_lead("https://www.linkedin.com/in/john-doe", "John Doe", "Founder", "Acme Corp")
    db.log_activity(lead_id, "connection_request", "Message: Hi John, ...")
    activities = db.get_activities_for_lead(lead_id)
    assert len(activities) == 1
    assert activities[0]["action_type"] == "connection_request"

def test_get_stats(db):
    db.add_lead("https://www.linkedin.com/in/john-doe", "John Doe", "Founder", "Acme Corp")
    db.add_lead("https://www.linkedin.com/in/jane-doe", "Jane Doe", "CEO", "Beta Inc")
    stats = db.get_stats()
    assert stats["total_leads"] == 2
    assert stats["pending"] == 2
    assert stats["accepted"] == 0

def test_daily_volume(db):
    db.add_lead("https://www.linkedin.com/in/john-doe", "John Doe", "Founder", "Acme Corp")
    db.add_lead("https://www.linkedin.com/in/jane-doe", "Jane Doe", "CEO", "Beta Inc")
    daily = db.get_daily_volume(days=7)
    assert len(daily) <= 7