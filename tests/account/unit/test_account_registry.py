import contextlib
from collections.abc import Generator
from unittest import mock

import pendulum
import pytest
from dependency_injector import providers
from sqlalchemy.exc import IntegrityError

from api.account.adapter.repository import AccountRepository
from api.account.domain.model import Account
from api.account.domain.service import AccountRegistry
from api.dependency.container import ApplicationContainer
from api.exceptions import DuplicatedError


@pytest.fixture
def mock_account_repository() -> mock.Mock:
    repo = mock.Mock(spec=AccountRepository)

    @contextlib.contextmanager
    def mock_transaction() -> Generator[AccountRepository, None, None]:
        yield repo

    repo.transaction = mock_transaction
    return repo


@pytest.fixture
def account_registry(
    container: ApplicationContainer,
    mock_account_repository: mock.Mock,
) -> AccountRegistry:
    container.uuid_generator.override(lambda: "test01")
    container.account.adapter.account_repository.override(providers.Factory(lambda: mock_account_repository))
    return container.account.domain.account_registry()


def test_register(account_registry: AccountRegistry, base_account: Account, mock_account_repository: mock.Mock):
    email = "test@test.com"
    plain_password = "plain-password"
    expected = base_account.model_copy(
        update=dict(
            id="test01",
            email="test@test.com",
            hashed_password="hashed-password",
            created_at=pendulum.datetime(2025, 9, 10, 10, 0, 0),
        ),
    )

    with mock.patch.object(pendulum.DateTime, "utcnow", return_value=pendulum.datetime(2025, 9, 10, 10, 0, 0)):
        with mock.patch("api.account.domain.model.security.hash_password", return_value="hashed-password"):
            account_registry.register(email=email, plain_password=plain_password)

    mock_account_repository.add.assert_called_once_with(expected)


def test_register_with_duplicated_email(
    account_registry: AccountRegistry,
    mock_account_repository: mock.Mock,
):
    mock_account_repository.add.side_effect = IntegrityError(
        statement="INSERT INTO accounts ...",
        params={},
        orig=Exception("UNIQUE constraint failed: accounts.email"),
    )

    with pytest.raises(DuplicatedError):
        account_registry.register(
            email="duplicated@test.com",
            plain_password="newpassword123",
        )
