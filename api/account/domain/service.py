from collections.abc import Callable

from sqlalchemy.exc import IntegrityError

from api import exceptions
from api.account.adapter import repository
from api.account.domain import model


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

    def authenticate(self, email: str, plain_password: str) -> bool:
        with self.account_repository.transaction():
            account = self.account_repository.find_by_email(email)
        if account is None:
            raise exceptions.NotFoundError("Account not found")
        return account.verify_password(plain_password)
