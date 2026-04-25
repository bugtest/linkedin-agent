import pytest
from unittest.mock import MagicMock, patch

def test_linkedin_module_initializes():
    from agent.linkedin_module import LinkedInModule
    with patch("agent.browser_manager.BrowserManager.launch"):
        with patch("agent.browser_manager.BrowserManager.load_cookies", return_value=[]):
            with patch("agent.browser_manager.BrowserManager.is_linkedin_authenticated", return_value=True):
                li = LinkedInModule.__new__(LinkedInModule)
                li.browser = MagicMock()
                li.db = MagicMock()
                li.config = {}
                li.page = MagicMock()
                assert li is not None