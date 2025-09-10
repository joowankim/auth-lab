import functools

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
