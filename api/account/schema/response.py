import pydantic


class AccountId(pydantic.BaseModel):
    account_id: str


class AccessToken(pydantic.BaseModel):
    access_token: str
