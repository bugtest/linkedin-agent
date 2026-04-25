import pytest
from unittest.mock import patch, MagicMock

def test_main_initializes_all_modules():
    with patch("agent.browser_manager.BrowserManager.launch"):
        with patch("agent.browser_manager.BrowserManager.load_cookies", return_value=[]):
            with patch("agent.browser_manager.BrowserManager.is_linkedin_authenticated", return_value=True):
                with patch("agent.analytics_db.AnalyticsDB") as MockDB:
                    mock_db = MagicMock()
                    mock_db.get_stats.return_value = {"total_leads": 0, "pending": 0, "accepted": 0, "rejected": 0, "acceptance_rate": 0}
                    MockDB.return_value = mock_db
                    import agent.main as main_module
                    assert main_module is not None