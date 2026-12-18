"""Debug helpers for the support team."""
import hashlib

from fastapi import APIRouter

router = APIRouter(prefix="/debug", tags=["debug"])


@router.get("/etag")
def etag(text: str) -> dict:
    """Cache key for a text, used by the front end."""
    # md5 sert juste de clé de cache ici, pas à de la sécu
    return {"etag": hashlib.md5(text.encode(), usedforsecurity=False).hexdigest()}
