"""API REST du TP : catalogue de produits."""

import os
import socket

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.calculs import prix_ttc
from app.database import Base, Produit, engine, get_session

VERSION = os.getenv("APP_VERSION", "1.0.0")
Base.metadata.create_all(bind=engine)
app = FastAPI(title="TP DevOps — API Catalogue", version=VERSION)


class ProduitIn(BaseModel):
    """Données attendues pour créer un produit."""

    nom: str = Field(min_length=1, max_length=100)
    prix_ht: float = Field(gt=0)
    stock: int = Field(default=0, ge=0)


def en_dict(produit: Produit) -> dict:
    """Convertit un produit en JSON en calculant son prix TTC."""
    return {
        "id": produit.id,
        "nom": produit.nom,
        "prix_ht": produit.prix_ht,
        "prix_ttc": prix_ttc(produit.prix_ht),
        "stock": produit.stock,
    }


@app.get("/")
def accueil():
    return {
        "message": "API Catalogue opérationnelle",
        "version": VERSION,
        "hote": socket.gethostname(),
    }


# Route utilisée pour vérifier l'état de l'API
@app.get("/health")
def health():
    """Sonde de santé utilisée par Docker et Kubernetes."""
    return {"status": "ok"}


@app.get("/produits")
def lister(session: Session = Depends(get_session)):
    return [en_dict(produit) for produit in session.query(Produit).order_by(Produit.id)]


@app.get("/produits/{produit_id}")
def lire(produit_id: int, session: Session = Depends(get_session)):
    produit = session.get(Produit, produit_id)
    if produit is None:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    return en_dict(produit)


@app.post("/produits", status_code=201)
def creer(donnees: ProduitIn, session: Session = Depends(get_session)):
    produit = Produit(**donnees.model_dump())
    session.add(produit)
    session.commit()
    session.refresh(produit)
    return en_dict(produit)
