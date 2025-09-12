import functools

import pendulum
import jwt
from passlib.context import CryptContext

from api.settings import settings


@functools.lru_cache(maxsize=1)
def get_password_context() -> CryptContext:
    return CryptContext(
        schemes=["bcrypt"],
        deprecated="auto",
        bcrypt__rounds=settings.bcrypt_rounds,
    )


def hash_password(plain_password: str) -> str:
    return get_password_context().hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return get_password_context().verify(plain_password, hashed_password)


ACCESS_TOKEN_SCHEME = "Bearer"


def issue_access_token(
    account_id: str, issued_at: pendulum.DateTime, expires_at: pendulum.DateTime
) -> str:
    payload = {
        "sub": account_id,
        "iat": int(issued_at.timestamp()),
        "exp": int(expires_at.timestamp()),
    }
    encoded = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return f"{ACCESS_TOKEN_SCHEME} {encoded}"


def verify_access_token(token: str) -> str:
    if token.startswith(f"{ACCESS_TOKEN_SCHEME} "):
        token = token[len(f"{ACCESS_TOKEN_SCHEME} ") :]
    decoded = jwt.decode(
        token, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
    )
    return decoded["sub"]
