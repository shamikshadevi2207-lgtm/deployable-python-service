import pytest
from fastapi.testclient import TestClient
from app.main import app, items

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_items():
    items.clear()
    yield
    items.clear()

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_create_and_read_item():
    payload = {"name": "Keyboard", "description": "USB keyboard", "price": 25.5, "quantity": 4}
    created = client.post("/items", json=payload)
    assert created.status_code == 201
    item_id = created.json()["id"]
    fetched = client.get(f"/items/{item_id}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Keyboard"

def test_validation_rejects_invalid_price():
    payload = {"name": "Mouse", "description": "", "price": -1, "quantity": 2}
    response = client.post("/items", json=payload)
    assert response.status_code == 422

def test_missing_item_returns_404():
    response = client.get("/items/999")
    assert response.status_code == 404

def test_update_and_delete_item():
    payload = {"name": "Mouse", "description": "", "price": 10, "quantity": 3}
    item_id = client.post("/items", json=payload).json()["id"]
    updated = {"name": "Mouse Pro", "description": "Wireless", "price": 15, "quantity": 5}
    assert client.put(f"/items/{item_id}", json=updated).json()["name"] == "Mouse Pro"
    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404
