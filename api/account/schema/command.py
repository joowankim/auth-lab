import pydantic


class SignUp(pydantic.BaseModel):
    email: str
    password: str
