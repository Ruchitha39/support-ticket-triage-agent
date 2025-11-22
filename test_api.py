import pytest
from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

def test_triage_basic():
    payload = {"description": "Checkout keeps failing with error 500 on mobile."}
    r = client.post("/triage", json=payload)
    assert r.status_code == 200
    j = r.json()
    assert "summary" in j
    assert "category" in j
    assert "severity" in j
    assert "classification" in j

def test_triage_empty():
    payload = {"description": ""}
    r = client.post("/triage", json=payload)
    assert r.status_code == 400

def test_triage_long():
    long_desc = "error " * 2000
    r = client.post("/triage", json={"description": long_desc})
    assert r.status_code == 200
    j = r.json()
    assert j["severity"] in ["Low", "Medium", "High", "Critical"]
