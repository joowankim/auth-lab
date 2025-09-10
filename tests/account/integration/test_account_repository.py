import pendulum
import pytest

from api.account.adapter.repository import AccountRepository
from api.account.domain.model import Account

from sqlalchemy.orm import Session


@pytest.fixture
def account(base_account: Account) -> Account:
    return base_account.model_copy(
        update=dict(
            id="test01",
            email="test@test.com",
            hashed_password="hashed-password",
            created_at=pendulum.datetime(2025, 9, 10, 10, 0, 0),
        )
    )


@pytest.fixture
def account_repository(db_session: Session) -> AccountRepository:
    return AccountRepository(db_session)


def test_insert_and_retrieve(account_repository: AccountRepository, account: Account):
    account_repository.add(account)
    retrieved = account_repository.find_by_id(account.id)

    assert retrieved == account