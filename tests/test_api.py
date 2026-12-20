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


def test_filter_by_month(client):
    client.post("/expenses", json={"description": "mercado", "category": "Mercado", "amount": 56.00, "date": "2026-12-10"})
    client.post("/expenses", json={"description": "uber", "category": "Transporte", "amount": 20.00, "date": "2026-11-30"})
    client.post("/expenses", json={"description": "pizza", "category": "Alimentação", "amount": 45.00, "date": "2027-01-01"})

    december = client.get("/expenses", params={"month": "2026-12"}).json()
    assert [e["description"] for e in december] == ["mercado"]

    summary = client.get("/expenses/summary", params={"month": "2026-12"}).json()
    assert summary == {"month": "2026-12", "total": 56.00,
                       "by_category": [{"category": "Mercado", "total": 56.00}]}

    # Sem filtro, continua trazendo tudo (compatibilidade).
    assert len(client.get("/expenses").json()) == 3


def test_rejects_invalid_month(client):
    assert client.get("/expenses", params={"month": "2026-13"}).status_code == 422
    assert client.get("/expenses/summary", params={"month": "dezembro"}).status_code == 422
