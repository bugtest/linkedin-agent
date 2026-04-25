import pytest
from unittest.mock import patch, MagicMock

def test_keyword_discovery():
    from agent.research_module import ResearchModule
    rm = ResearchModule.__new__(ResearchModule)
    rm.llm = MagicMock()
    rm.llm._call_llm = MagicMock(return_value="CRM | High | Low\nSaaS outbound | Medium | Medium")
    results = rm.discover_keywords(["CRM", "SaaS outbound"])
    assert len(results) >= 1

def test_competitor_intel():
    from agent.research_module import ResearchModule
    rm = ResearchModule.__new__(ResearchModule)
    rm.llm = MagicMock()
    rm.llm._call_llm = MagicMock(return_value="Salesforce is a market leader in CRM SaaS.")
    insights = rm.get_competitor_intel("Salesforce")
    assert isinstance(insights, str)