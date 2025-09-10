from api.account.domain import service
from api.account.schema import command, response


class SignUpHandler:
    def __init__(self, account_registry: service.AccountRegistry):
        self.account_registry = account_registry

    def handle(self, cmd: command.SignUp) -> response.AccountId:
        account_id = self.account_registry.register(
            email=cmd.email, plain_password=cmd.password
        )
        return response.AccountId(account_id=account_id)
