from typing import Self

import pendulum

from api import common, security


class Account(common.Entity):
    email: str
    hashed_password: str
    created_at: common.DateTime

    @classmethod
    def newbie(cls, id: str, email: str, plain_password: str) -> Self:
        hashed_password = security.hash_password(plain_password)
        created_at = pendulum.DateTime.utcnow()
        return cls(
            id=id,
            email=email,
            hashed_password=hashed_password,
            created_at=created_at,
        )
