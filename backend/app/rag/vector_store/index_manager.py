"""
Gestion de l'index Pinecone : création, vérification, suppression.

Utilisé pour initialiser l'index avant le premier usage du RAG.
"""
from typing import Optional

from pinecone import Pinecone, ServerlessSpec, Metric

from app.config import get_settings


# Dimensions selon le modèle d'embedding OpenAI
EMBEDDING_DIMENSIONS = {
    "text-embedding-3-small": 1536,
    "text-embedding-3-large": 3072,
    "text-embedding-ada-002": 1536,
}


def get_pinecone_client() -> Pinecone:
    """Retourne un client Pinecone configuré."""
    settings = get_settings()
    if not settings.pinecone_api_key:
        raise ValueError("PINECONE_API_KEY manquant dans .env")
    return Pinecone(api_key=settings.pinecone_api_key)


def get_index_config(
    name: Optional[str] = None,
    dimension: Optional[int] = None,
    region: Optional[str] = None,
) -> dict:
    """Construit la configuration de l'index depuis les settings."""
    s = get_settings()
    return {
        "name": name or s.pinecone_index_name,
        "dimension": dimension or EMBEDDING_DIMENSIONS.get(
            s.openai_embedding_model, 1536
        ),
        "region": region or s.pinecone_environment or "us-east-1",
    }


def index_exists(name: Optional[str] = None) -> bool:
    """Vérifie si l'index existe déjà."""
    pc = get_pinecone_client()
    config = get_index_config(name=name)
    index_name = config["name"]
    existing = [idx.name for idx in pc.list_indexes()]
    return index_name in existing


def create_index(
    name: Optional[str] = None,
    dimension: Optional[int] = None,
    region: Optional[str] = None,
    cloud: str = "aws",
) -> str:
    """
    Crée l'index Pinecone (serverless).
    Retourne le nom de l'index créé.
    Lève une erreur si l'index existe déjà.
    """
    pc = get_pinecone_client()
    config = get_index_config(name=name, dimension=dimension, region=region)

    if index_exists(name=config["name"]):
        raise ValueError(f"L'index '{config['name']}' existe déjà.")

    spec = ServerlessSpec(cloud=cloud, region=config["region"])
    pc.create_index(
        name=config["name"],
        dimension=config["dimension"],
        metric=Metric.COSINE,
        spec=spec,
    )
    return config["name"]


def create_index_if_not_exists(
    name: Optional[str] = None,
    dimension: Optional[int] = None,
    region: Optional[str] = None,
    cloud: str = "aws",
) -> str:
    """
    Crée l'index seulement s'il n'existe pas.
    Retourne le nom de l'index (créé ou existant).
    """
    config = get_index_config(name=name, dimension=dimension, region=region)
    if index_exists(name=config["name"]):
        return config["name"]
    return create_index(
        name=config["name"],
        dimension=config["dimension"],
        region=config["region"],
        cloud=cloud,
    )
