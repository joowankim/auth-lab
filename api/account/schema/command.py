import pydantic


class SignUp(pydantic.BaseModel):
    email: str
    password: str


class SignIn(pydantic.BaseModel):
    email: str
    password: str
