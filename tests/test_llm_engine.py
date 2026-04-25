import pytest
from unittest.mock import patch

def test_personalize_connection_request():
    from agent.llm_engine import LLMEngine
    engine = LLMEngine(provider="openai", model="gpt-4")
    result = engine.personalize(
        template="Hi {first_name}, I help SaaS founders at {company}...",
        variables={"first_name": "Jane", "company": "Acme Corp"}
    )
    assert "Jane" in result
    assert "Acme Corp" in result

def test_generate_comment():
    from agent.llm_engine import LLMEngine
    engine = LLMEngine(provider="openai", model="gpt-4")
    with patch("openai.OpenAI") as mock_client:
        mock_client.return_value.chat.completions.create.return_value.choices[0].message.content = "Great insight."
        result = engine.generate_comment(
            prospect_name="Jane",
            company="Acme Corp",
            post_excerpt="We just launched our new feature..."
        )
        assert "Jane" in str(result)