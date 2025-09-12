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

    def find_by_email(self, email: str) -> model.Account | None:
        record = (
            self.db.query(self._model_cls)
            .filter(self._model_cls.email == email)
            .first()
        )
        return record and self.dehydrate(record)


class AccessSessionRepository(
    common.SQLRepository[model.AccessSession, database.AccessSession]
):
    def __init__(self, db: Session):
        super().__init__(db, database.AccessSession)

    def hydrate(self, obj: model.AccessSession) -> database.AccessSession:
        return database.AccessSession(
            id=obj.id,
            account_id=obj.account_id,
            created_at=obj.created_at,
            expires_at=obj.expires_at,
        )

    def dehydrate(self, record: database.AccessSession) -> model.AccessSession:
        return model.AccessSession(
            id=record.id,
            account_id=record.account_id,
            created_at=pendulum.instance(record.created_at),
            expires_at=pendulum.instance(record.expires_at),
        )

    def save(self, obj: model.AccessSession) -> None:
        self.db.query(database.AccessSession).filter(
            database.AccessSession.account_id == obj.account_id
        ).delete()

        new_session = self.hydrate(obj)
        self.db.add(new_session)
        self.db.flush()

    def delete(self, obj: model.AccessSession) -> None:
        self.db.query(database.AccessSession).filter(
            database.AccessSession.account_id == obj.account_id
        ).delete()
        self.db.flush()

    def find_by_account_id(self, account_id: str) -> model.AccessSession | None:
        record = (
            self.db.query(self._model_cls)
            .filter(self._model_cls.account_id == account_id)
            .first()
        )
        return record and self.dehydrate(record)
