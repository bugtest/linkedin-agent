import pytest
from unittest.mock import patch, MagicMock

def test_load_cookies():
    from agent.browser_manager import BrowserManager
    with patch("builtins.open", MagicMock()):
        with patch("os.path.exists", return_value=True):
            with patch("json.load", return_value=[{"name": "li_at", "value": "abc", "domain": ".linkedin.com"}]):
                with patch("playwright.sync_api.sync_playwright") as mock_pw:
                    mock_browser = MagicMock()
                    mock_context = MagicMock()
                    mock_page = MagicMock()
                    mock_pw.return_value.__enter__.return_value.chromium.launch.return_value = mock_browser
                    mock_browser.new_context.return_value = mock_context
                    mock_context.new_page.return_value = mock_page
                    mock_context.add_cookies.return_value = None
                    bm = BrowserManager(cookies_path="fake.json")
                    bm.launch()
                    assert bm.context is not None
                    bm.close()
