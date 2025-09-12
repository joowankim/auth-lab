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

    def verify_password(self, plain_password: str) -> bool:
        return security.verify_password(plain_password, self.hashed_password)


class AccessSession(common.Entity):
    account_id: str
    created_at: common.DateTime
    expires_at: common.DateTime

    @property
    def is_expired(self) -> bool:
        return pendulum.DateTime.utcnow() >= self.expires_at

    @classmethod
    def create(cls, id: str, account_id: str, ttl_seconds: int) -> Self:
        created_at = pendulum.DateTime.utcnow()
        expires_at = created_at.add(seconds=ttl_seconds)
        return cls(
            id=id,
            account_id=account_id,
            created_at=created_at,
            expires_at=expires_at,
        )
