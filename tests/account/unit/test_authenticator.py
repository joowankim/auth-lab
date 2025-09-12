import contextlib
from collections.abc import Generator
from unittest import mock

import pytest
from dependency_injector import providers

from api.account.adapter.repository import AccountRepository
from api.account.domain.model import Account
from api.account.domain.service import Authenticator
from api.dependency.container import ApplicationContainer
from api.exceptions import NotFoundError, UnauthorizedError


@pytest.fixture
def mock_account_repository() -> mock.Mock:
    repo = mock.Mock(spec=AccountRepository)

    @contextlib.contextmanager
    def mock_transaction() -> Generator[AccountRepository, None, None]:
        yield repo

    repo.transaction = mock_transaction
    return repo


@pytest.fixture
def authenticator(
    container: ApplicationContainer,
    mock_account_repository: mock.Mock,
) -> Authenticator:
    container.account.adapter.account_repository.override(
        providers.Factory(lambda: mock_account_repository)
    )
    return container.account.domain.authenticator()


def test_authenticate_with_valid_credentials(
    authenticator: Authenticator,
    base_account: Account,
    mock_account_repository: mock.Mock,
):
    email = "test@test.com"
    plain_password = "correct-password"

    mock_account_repository.find_by_email.return_value = base_account

    with mock.patch("api.security.verify_password", return_value=True):
        result = authenticator.authenticate(email, plain_password)

    assert result == base_account


def test_authenticate_with_invalid_password(
    authenticator: Authenticator,
    base_account: Account,
    mock_account_repository: mock.Mock,
):
    email = "test@test.com"
    plain_password = "wrong-password"

    mock_account_repository.find_by_email.return_value = base_account

    with mock.patch("api.security.verify_password", return_value=False):
        with pytest.raises(UnauthorizedError, match="Invalid password"):
            authenticator.authenticate(email, plain_password)


def test_authenticate_with_nonexistent_email(
    authenticator: Authenticator,
    mock_account_repository: mock.Mock,
):
    email = "nonexistent@test.com"
    plain_password = "any-password"

    mock_account_repository.find_by_email.return_value = None

    with pytest.raises(NotFoundError, match="Account not found"):
        authenticator.authenticate(email, plain_password)
