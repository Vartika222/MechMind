from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.models import AppUser
from app.auth.tokens import read_access_token
from app.config import Settings, get_settings
from app.db import get_engine, get_session
from app.platform.problems import Problem
from app.platform.rate_limit import enforce

SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionDep = Annotated[Session, Depends(get_session)]

_bearer = HTTPBearer(auto_error=False)


def require_login_enabled(settings: SettingsDep) -> None:
    if not settings.login_enabled:
        raise Problem(503, "login_not_configured", "Login is not configured on this server")


def current_user(
    _: Annotated[None, Depends(require_login_enabled)],
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    settings: SettingsDep,
    session: SessionDep,
) -> AppUser:
    """Put this on every endpoint that isn't public. Also applies the per-user rate limit."""
    user_id = read_access_token(credentials.credentials, settings) if credentials else None
    if user_id is None:
        raise Problem(401, "not_signed_in", "Sign in first", {"WWW-Authenticate": "Bearer"})
    enforce(
        get_engine(),
        "api-user",
        str(user_id),
        settings.api_limit_per_user,
        settings.api_limit_per_user_window_seconds,
    )
    user = session.get(AppUser, user_id)
    if user is None or user.disabled_at is not None:
        raise Problem(403, "account_disabled", "This account can't sign in")
    return user


CurrentUser = Annotated[AppUser, Depends(current_user)]
