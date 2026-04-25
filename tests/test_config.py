import pytest
import os
import tempfile

@pytest.fixture
def config_file():
    fd, path = tempfile.mkstemp(suffix=".yaml")
    with os.fdopen(fd, "w") as f:
        f.write("""
user:
  name: "Test User"
  linkedin_url: "https://linkedin.com/in/test"
outreach:
  daily_request_cap: 25
  delay_between_requests_min: 20
  delay_between_requests_max: 60
llm:
  provider: "openai"
  model: "gpt-4"
  api_key: "env:OPENAI_API_KEY"
""")
    yield path
    os.unlink(path)

def test_load_config(config_file):
    from agent.config import load_config
    cfg = load_config(config_file)
    assert cfg["user"]["name"] == "Test User"
    assert cfg["outreach"]["daily_request_cap"] == 25
    assert cfg["llm"]["api_key"] == "env:OPENAI_API_KEY"

def test_env_override():
    os.environ["OPENAI_API_KEY"] = "sk-test-key"
    from agent.config import _resolve_env_var
    assert _resolve_env_var("env:OPENAI_API_KEY") == "sk-test-key"
    del os.environ["OPENAI_API_KEY"]