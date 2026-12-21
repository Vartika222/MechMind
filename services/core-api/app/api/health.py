from fastapi import APIRouter
from pydantic import BaseModel

from app import __version__

router = APIRouter(prefix="/v1")


class Ping(BaseModel):
    status: str
    service: str
    version: str


@router.get("/ping")
def ping() -> Ping:
    return Ping(status="ok", service="core-api", version=__version__)
