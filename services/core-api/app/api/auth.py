import logging
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert

from app.auth.deps import CurrentUser, SessionDep, SettingsDep, require_login_enabled
from app.auth.firebase import (
    GoogleKeys,
    InvalidFirebaseToken,
    KeysUnavailable,
    get_google_keys,
    verified_phone,
)
from app.auth.models import AppUser, uuid7
from app.auth.tokens import issue_access_token
from app.db import get_engine
from app.platform.client_ip import client_ip, ip_bucket
from app.platform.problems import Problem
from app.platform.rate_limit import enforce

log = logging.getLogger(__name__)
router = APIRouter(prefix="/v1")


class SessionRequest(BaseModel):
    firebase_id_token: str = Field(min_length=1, max_length=4096)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    phone: str
    name: str | None
    lang: str


class SessionResponse(BaseModel):
    access_token: str
    expires_in: int
    user: UserOut


def limit_logins_by_ip(
    request: Request,
    settings: SettingsDep,
    _: Annotated[None, Depends(require_login_enabled)],
) -> None:
    address = client_ip(request, settings.trusted_proxy_hops)
    enforce(
        get_engine(),
        "login-ip",
        ip_bucket(address),
        settings.login_limit_per_ip,
        settings.login_limit_per_ip_window_seconds,
    )


@router.post("/auth/session", dependencies=[Depends(limit_logins_by_ip)])
def create_session(
    body: SessionRequest,
    settings: SettingsDep,
    session: SessionDep,
    keys: Annotated[GoogleKeys, Depends(get_google_keys)],
) -> SessionResponse:
    try:
        phone = verified_phone(body.firebase_id_token, settings.firebase_project_id, keys)
    except InvalidFirebaseToken as exc:
        log.info("rejected Firebase token: %s", exc)
        raise Problem(401, "invalid_token", "The login token is not valid") from exc
    except KeysUnavailable as exc:
        log.warning("Google signing keys unavailable")
        raise Problem(
            503, "login_unavailable", "Login is temporarily unavailable", {"Retry-After": "30"}
        ) from exc

    if not phone.startswith(settings.auth_allowed_phone_prefix):
        raise Problem(403, "phone_region_not_allowed", "This phone region is not supported")
    enforce(
        get_engine(),
        "login-phone",
        phone,
        settings.login_limit_per_phone,
        settings.login_limit_per_phone_window_seconds,
    )

    # Upsert, so two logins at once for a new number can't create two users.
    upsert = (
        insert(AppUser)
        .values(id=uuid7(), phone=phone)
        .on_conflict_do_update(index_elements=[AppUser.phone], set_={"last_login_at": func.now()})
        .returning(AppUser)
    )
    user = session.scalars(upsert, execution_options={"populate_existing": True}).one()
    if user.disabled_at is not None:
        raise Problem(403, "account_disabled", "This account can't sign in")
    response = SessionResponse(
        access_token=issue_access_token(user.id, settings),
        expires_in=settings.access_token_ttl_seconds,
        user=UserOut.model_validate(user),
    )
    session.commit()
    return response


@router.get("/me")
def me(user: CurrentUser) -> UserOut:
    return UserOut.model_validate(user)
