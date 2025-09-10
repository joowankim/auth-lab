from typing import Annotated, TypeAlias


import pendulum
import pydantic


DateTime: TypeAlias = Annotated[
    pendulum.DateTime,
    pydantic.PlainValidator(lambda v: pendulum.instance(v) if not isinstance(v, pendulum.DateTime) else v)
]