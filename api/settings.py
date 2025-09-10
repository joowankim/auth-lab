import pydantic


class Settings(pydantic.BaseModel):
    postgres_url: str = ""

    bcrypt_rounds: int = 12


settings = Settings()
