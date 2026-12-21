from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# core-api owns the `app` schema only (ADR 0002). kg/rag belong to diag.
APP_SCHEMA = "app"


class Base(DeclarativeBase):
    metadata = MetaData(schema=APP_SCHEMA)
