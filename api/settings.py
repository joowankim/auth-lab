import os

import pydantic


class Settings(pydantic.BaseModel):
    postgres_url: str

    bcrypt_rounds: int = 12
    access_token_expires_in: int = 60 * 60 * 24 * 7
    jwt_secret: str = "test-jwt-secret"
    jwt_algorithm: str = "HS256"


_postgres_url: str = os.getenv("POSTGRES_URL", "")
settings = Settings(postgres_url=_postgres_url)
