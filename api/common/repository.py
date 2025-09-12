import contextlib
from collections.abc import Callable, Generator
from typing import Generic, TypeVar, TypeAlias
import abc

from sqlalchemy.orm import Session

from api import database
from api.common import entity


E = TypeVar("E", bound=entity.Entity)
R = TypeVar("R", bound=database.EntityBase)


class SQLRepository(abc.ABC, Generic[E, R]):
    def __init__(self, db: Session, model_cls: type[R]):
        self.db = db
        self._model_cls = model_cls

    @abc.abstractmethod
    def hydrate(self, obj: E) -> R:
        raise NotImplementedError

    @abc.abstractmethod
    def dehydrate(self, record: R) -> E:
        raise NotImplementedError

    @contextlib.contextmanager
    def transaction(self) -> Generator[Session, None, None]:
        try:
            yield self.db
            self.db.commit()
        except Exception as exc:
            self.db.rollback()
            raise exc

    def add(self, obj: E) -> None:
        record = self.hydrate(obj)
        self.db.add(record)
        self.db.flush()

    def find_by_id(self, id: str) -> E | None:
        record = self.db.query(self._model_cls).filter(self._model_cls.id == id).first()
        return record and self.dehydrate(record)
