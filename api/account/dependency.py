from dependency_injector import containers, providers

from api.account.adapter.repository import AccountRepository


class AdapterContainer(containers.DeclarativeContainer):
    db_session = providers.Dependency()

    account_repository = providers.Factory(
        AccountRepository,
        db=db_session,
    )


class AccountContainer(containers.DeclarativeContainer):
    db_session = providers.Dependency()

    adapter = providers.Container(
        AdapterContainer,
        db_session=db_session,
    )
