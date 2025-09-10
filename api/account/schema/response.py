import pydantic


class AccountId(pydantic.BaseModel):
    account_id: str
