import pydantic


class Entity(pydantic.BaseModel):
    id: str
