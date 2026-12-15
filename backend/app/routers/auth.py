"""FR-01: registration with explicit consent, and login."""

from fastapi import APIRouter, Request, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from ..deps import DbDep, SettingsDep
from ..errors import ApiError
from ..models import Consent, User
from ..rate_limit import client_key
from ..schemas import Error, LoginRequest, RegisterRequest, TokenResponse, UserOut
from ..security import DUMMY_HASH, create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

CONSENT_TYPE = "data_processing"


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserOut,
             responses={409: {"model": Error}, 422: {"model": Error}})
def register(body: RegisterRequest, db: DbDep, settings: SettingsDep, request: Request) -> User:
    request.app.state.limiter.check(client_key(request, "register"),
                                    settings.rate_limit_login, settings.rate_limit_window_seconds)
    if not body.consent_data_processing:
        raise ApiError(422, "consent_required", "Explicit consent to data processing is required")
    email = body.email.lower()
    if db.scalar(select(User.id).where(func.lower(User.email) == email)):
        raise ApiError(409, "email_taken", "Email is already registered")
    user = User(email=email, password_hash=hash_password(body.password),
                display_name=body.display_name.strip())
    user.consents.append(Consent(consent_type=CONSENT_TYPE,
                                 policy_version=settings.consent_policy_version))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:  # race on unique email
        db.rollback()
        raise ApiError(409, "email_taken", "Email is already registered") from exc
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse, responses={401: {"model": Error}, 429: {"model": Error}})
def login(body: LoginRequest, db: DbDep, settings: SettingsDep, request: Request) -> TokenResponse:
    request.app.state.limiter.check(client_key(request, "login"),
                                    settings.rate_limit_login, settings.rate_limit_window_seconds)
    user = db.scalar(select(User).where(func.lower(User.email) == body.email.lower()))
    ok = verify_password(user.password_hash if user else DUMMY_HASH, body.password)
    if not user or not ok or not user.is_active:
        raise ApiError(401, "invalid_credentials", "Email or password is incorrect")
    token = create_access_token(user.id, settings.secret_key, settings.jwt_algorithm,
                                settings.jwt_expire_minutes)
    return TokenResponse(access_token=token, expires_in=settings.jwt_expire_minutes * 60)
