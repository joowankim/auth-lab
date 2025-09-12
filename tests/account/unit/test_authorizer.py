import contextlib
from collections.abc import Generator
from unittest import mock

import pendulum
import pytest
from dependency_injector import providers

from api.account.adapter.repository import AccessSessionRepository
from api.account.domain.model import Account, AccessSession
from api.account.domain.service import Authenticator, Authorizer
from api.dependency.container import ApplicationContainer
from api.exceptions import NotFoundError, UnauthorizedError


@pytest.fixture
def mock_access_session_repository() -> mock.Mock:
    repo = mock.Mock(spec=AccessSessionRepository)

    @contextlib.contextmanager
    def mock_transaction() -> Generator[AccessSessionRepository, None, None]:
        yield repo

    repo.transaction = mock_transaction
    return repo


@pytest.fixture
def mock_authenticator() -> mock.Mock:
    return mock.Mock(spec=Authenticator)


@pytest.fixture
def authorizer(
    container: ApplicationContainer,
    mock_access_session_repository: mock.Mock,
    mock_authenticator: mock.Mock,
) -> Authorizer:
    container.account.adapter.access_session_repository.override(
        providers.Factory(lambda: mock_access_session_repository)
    )
    container.account.domain.authenticator.override(
        providers.Factory(lambda: mock_authenticator)
    )
    return container.account.domain.authorizer()


def test_authorize_with_valid_credentials(
    authorizer: Authorizer,
    base_account: Account,
    mock_authenticator: mock.Mock,
    mock_access_session_repository: mock.Mock,
):
    email = "test@test.com"
    plain_password = "correct-password"
    expected_token = "mock-access-token"

    mock_authenticator.authenticate.return_value = base_account

    with mock.patch("pendulum.DateTime.utcnow") as mock_utcnow:
        created_at = pendulum.datetime(2025, 9, 12, 10, 0, 0)
        mock_utcnow.return_value = created_at

        with mock.patch("api.security.issue_access_token", return_value=expected_token):
            result = authorizer.authorize(email, plain_password)

    # Verify the access session was created correctly
    saved_session = mock_access_session_repository.save.call_args[0][0]
    assert isinstance(saved_session, AccessSession)
    assert saved_session.account_id == base_account.id
    assert saved_session.created_at == created_at

    assert result == expected_token


def test_authorize_with_authentication_failure(
    authorizer: Authorizer,
    mock_authenticator: mock.Mock,
):
    email = "test@test.com"
    plain_password = "wrong-password"

    mock_authenticator.authenticate.side_effect = UnauthorizedError("Invalid password")

    with pytest.raises(UnauthorizedError, match="Invalid password"):
        authorizer.authorize(email, plain_password)


def test_authorize_with_nonexistent_account(
    authorizer: Authorizer,
    mock_authenticator: mock.Mock,
):
    email = "nonexistent@test.com"
    plain_password = "any-password"

    mock_authenticator.authenticate.side_effect = NotFoundError("Account not found")

    with pytest.raises(NotFoundError, match="Account not found"):
        authorizer.authorize(email, plain_password)
