from collections.abc import Callable

from sqlalchemy.exc import IntegrityError

from api import exceptions
from api.account.adapter import repository
from api.account.domain import model
from api import security


class AccountRegistry:
    def __init__(
        self,
        id_generator: Callable[[], str],
        account_repository: repository.AccountRepository,
    ):
        self.id_generator = id_generator
        self.account_repository = account_repository

    def register(self, email: str, plain_password: str) -> str:
        account_id = self.id_generator()
        new_account = model.Account.newbie(
            id=account_id, email=email, plain_password=plain_password
        )
        try:
            with self.account_repository.transaction():
                self.account_repository.add(new_account)
        except IntegrityError:
            raise exceptions.DuplicatedError()
        return account_id


class Authenticator:
    def __init__(self, account_repository: repository.AccountRepository):
        self.account_repository = account_repository

    def authenticate(self, email: str, plain_password: str) -> model.Account:
        with self.account_repository.transaction():
            account = self.account_repository.find_by_email(email)
        if account is None:
            raise exceptions.NotFoundError("Account not found")
        is_verified = account.verify_password(plain_password)
        if not is_verified:
            raise exceptions.UnauthorizedError("Invalid password")
        return account


class Authorizer:
    def __init__(
        self,
        id_generator: Callable[[], str],
        authenticator: Authenticator,
        access_session_repository: repository.AccessSessionRepository,
        access_token_expires_in: int,
    ):
        self.id_generator = id_generator
        self.authenticator = authenticator
        self.access_session_repository = access_session_repository
        self.access_token_expires_in = access_token_expires_in

    def authorize(self, email: str, plain_password: str) -> str:
        account = self.authenticator.authenticate(email, plain_password)
        access_session = model.AccessSession.create(
            id=self.id_generator(),
            account_id=account.id,
            ttl_seconds=self.access_token_expires_in,
        )
        with self.access_session_repository.transaction():
            self.access_session_repository.save(access_session)
        return security.issue_access_token(
            account_id=account.id,
            issued_at=access_session.created_at,
            expires_at=access_session.expires_at,
        )
