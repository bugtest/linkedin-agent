import pytest
from agent.dashboard import create_app

@pytest.fixture
def client():
    app = create_app(db=None)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
