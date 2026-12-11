import threading
import time
from functools import lru_cache

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from supabase import create_client

from app.config import SUPABASE_URL, SUPABASE_KEY, AUTH_CACHE_TTL
from app.dependencies import get_db
from app.models.models import User
from app.utils.response import SuccessResponse, ErrorResponse


security = HTTPBearer()


def get_supabase_client():
    """Returns a new Supabase client (use for calls that store a session on the client)"""
    return create_client(SUPABASE_URL, SUPABASE_KEY)


@lru_cache(maxsize=1)
def _shared_supabase_client():
    """Shared client for stateless calls such as token verification"""
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def register_user_in_supabase(email: str, password: str):
    """Register a new user in Supabase Auth (for admin users only)"""
    try:
        supabase = get_supabase_client()
        auth_response = supabase.auth.admin.create_user(
            {
                "email": email,
                "password": password,
                "email_confirm": True,
            }
        )

        if not auth_response.user:
            return ErrorResponse(code=400, message="User creation failed")

        return SuccessResponse(
            code=201,
            message="User created successfully",
            data={"user_id": auth_response.user.id}
        )
    except Exception as e:
        return ErrorResponse(code=400, message=str(e))


def authenticate_user(email: str, password: str):
    """Authenticate user with Supabase and return session"""
    try:
        # Fresh client: sign-in stores the session on the client instance
        supabase = get_supabase_client()
        auth_response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        if not auth_response.user:
            return ErrorResponse(code=401, message="Invalid email or password")

        return SuccessResponse(
            code=200,
            message="Authentication successful",
            data={
                "user": auth_response.user,
                "session": auth_response.session
            }
        )
    except Exception:
        return ErrorResponse(code=401, message="Invalid email or password")


# token -> (supabase_uid, expires_at). Avoids a Supabase round trip on every request.
_token_cache: dict[str, tuple[str, float]] = {}
_token_cache_lock = threading.Lock()
_TOKEN_CACHE_MAX = 1000


def _unauthorized(detail: str = "Invalid authentication credentials"):
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Verify the Supabase JWT and return the Supabase user id"""
    token = credentials.credentials
    now = time.monotonic()

    with _token_cache_lock:
        cached = _token_cache.get(token)
        if cached and cached[1] > now:
            return cached[0]

    try:
        response = _shared_supabase_client().auth.get_user(token)
    except Exception:
        raise _unauthorized()
    if not response or not response.user:
        raise _unauthorized()

    uid = response.user.id
    with _token_cache_lock:
        if len(_token_cache) >= _TOKEN_CACHE_MAX:
            for key in [k for k, (_, exp) in _token_cache.items() if exp <= now] or list(_token_cache):
                _token_cache.pop(key, None)
        _token_cache[token] = (uid, now + AUTH_CACHE_TTL)
    return uid


def get_current_user(
    supabase_uid: str = Depends(verify_token),
    db: Session = Depends(get_db),
):
    """Get current authenticated user from local database"""
    local_user = db.query(User).filter(User.supabase_uid == supabase_uid).first()
    if not local_user or local_user.is_active != 1:
        raise _unauthorized("User not found or inactive")

    return SuccessResponse(
        code=200,
        message="User authenticated",
        data={
            "user_id": local_user.id,
            "supabase_uid": local_user.supabase_uid,
            "email": local_user.email,
            "is_active": local_user.is_active,
        }
    )
