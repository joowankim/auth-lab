from sqlalchemy import create_engine, Column, String, DateTime
from sqlalchemy.orm import Session, sessionmaker, declarative_base

from api.settings import settings


def connect_db() -> Session:
    engine = create_engine(settings.postgres_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


Base = declarative_base()


class EntityBase(Base):
    __abstract__ = True

    id = Column(String, primary_key=True)


class Account(EntityBase):
    __tablename__ = "accounts"

    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)


class AccessSession(EntityBase):
    __tablename__ = "access_sessions"

    account_id = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)
