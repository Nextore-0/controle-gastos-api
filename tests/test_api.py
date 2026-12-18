"""Testes da API com pytest + FastAPI TestClient."""
import os
import tempfile

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(monkeypatch):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    tmp.close()
    monkeypatch.setenv("EXPENSES_DB", tmp.name)
    from app.main import app

    with TestClient(app) as client:
        yield client
    os.unlink(tmp.name)


def test_create_and_list_expense(client):
    response = client.post(
        "/expenses",
        json={"description": "mercado", "category": "Mercado", "amount": 56.00, "date": "2026-12-10"},
    )
    assert response.status_code == 201
    assert response.json()["amount"] == 56.00

    response = client.get("/expenses")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_summary_groups_by_category(client):
    client.post("/expenses", json={"description": "mercado", "category": "Mercado", "amount": 56.00, "date": "2026-12-10"})
    client.post("/expenses", json={"description": "uber", "category": "Transporte", "amount": 20.00, "date": "2026-12-10"})

    response = client.get("/expenses/summary")
    assert response.status_code == 200
    assert response.json()["total"] == 76.00
    assert {c["category"]: c["total"] for c in response.json()["by_category"]} == {
        "Mercado": 56.00,
        "Transporte": 20.00,
    }


def test_rejects_negative_amount(client):
    response = client.post(
        "/expenses",
        json={"description": "mercado", "category": "Mercado", "amount": -10, "date": "2026-12-10"},
    )
    assert response.status_code == 422

