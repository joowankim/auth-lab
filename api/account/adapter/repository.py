from sqlalchemy.orm import Session

from api import common, database
from api.account.domain import model

import pendulum


class AccountRepository(common.SQLRepository[model.Account, database.Account]):
    def __init__(self, db: Session):
        super().__init__(db, database.Account)

    def hydrate(self, obj: model.Account) -> database.Account:
        return database.Account(
            id=obj.id,
            email=obj.email,
            hashed_password=obj.hashed_password,
            created_at=obj.created_at,
        )

    def dehydrate(self, record: database.Account) -> model.Account:
        return model.Account(
            id=record.id,
            email=record.email,
            hashed_password=record.hashed_password,
            created_at=pendulum.instance(record.created_at),
        )
