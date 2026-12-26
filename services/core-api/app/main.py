from fastapi import FastAPI

from app import __version__
from app.api import auth, health
from app.config import get_settings
from app.platform.body_limit import BodyLimitMiddleware
from app.platform.problems import install_problem_handlers

app = FastAPI(title="MechMind core-api", version=__version__)
app.add_middleware(BodyLimitMiddleware, max_bytes=get_settings().max_body_bytes)
install_problem_handlers(app)
app.include_router(health.router)
app.include_router(auth.router)
