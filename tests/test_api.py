"""Tests d'intégration de l'API avec une base SQLite de test."""

import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_creer_puis_lire_un_produit():
    created = client.post(
        "/produits",
        json={"nom": "Clavier", "prix_ht": 50, "stock": 3},
    )
    assert created.status_code == 201
    produit = created.json()
    assert produit["prix_ttc"] == 59.5
    assert client.get(f"/produits/{produit['id']}").json()["nom"] == "Clavier"


def test_produit_inexistant():
    assert client.get("/produits/999999").status_code == 404


def test_prix_negatif_refuse():
    response = client.post("/produits", json={"nom": "X", "prix_ht": -1})
    assert response.status_code == 422
