import os

import pydantic


class Settings(pydantic.BaseModel):
    postgres_url: str

    bcrypt_rounds: int = 12


_postgres_url: str = os.getenv("POSTGRES_URL", "")
settings = Settings(postgres_url=_postgres_url)
