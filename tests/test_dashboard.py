import pytest
from agent.dashboard import create_app

def test_app_created():
    app = create_app()
    assert app is not None
    assert app.name == "agent.dashboard"

def test_overview_route(client):
    response = client.get("/")
    assert response.status_code == 200
