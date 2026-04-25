import pytest
from agent.templates import TemplateEngine

def test_connection_request_personalization():
    engine = TemplateEngine()
    variants = engine.get_connection_request_variants()
    assert len(variants) >= 1
    msg = engine.personalize(variants[0], {
        "first_name": "Jane",
        "company": "Acme Corp",
        "title": "Founder",
        "your_name": "John"
    })
    assert "Jane" in msg
    assert "Acme Corp" in msg

def test_no_undefined_variables_left():
    engine = TemplateEngine()
    variants = engine.get_connection_request_variants()
    msg = engine.personalize(variants[0], {
        "first_name": "Test",
        "company": "TestCo",
        "title": "CEO",
        "your_name": "Me"
    })
    assert "{" not in msg