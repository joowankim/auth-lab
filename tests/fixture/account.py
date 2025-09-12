import pendulum
import pytest

from api.account.domain.model import Account


@pytest.fixture
def base_account() -> Account:
    return Account(
        id="test-id",
        email="test@test.com",
        hashed_password="hashed-password",
        created_at=pendulum.datetime(2025, 9, 10, 10, 0, 0),
    )
