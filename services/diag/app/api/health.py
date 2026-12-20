from fastapi import APIRouter
from pydantic import BaseModel

from app import __version__

router = APIRouter(prefix="/v1")


class Health(BaseModel):
    status: str
    version: str
    kg_version: str | None


@router.get("/health")
def health() -> Health:
    # kg_version is read from the kg schema once the OBDex loader exists.
    return Health(status="ok", version=__version__, kg_version=None)
