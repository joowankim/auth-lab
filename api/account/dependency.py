from dependency_injector import containers, providers

from api.account.adapter.repository import AccountRepository, AccessSessionRepository
from api.account.domain.service import AccountRegistry, Authenticator, Authorizer
from api.account.handlers import SignUpHandler, SignInHandler
from api.settings import settings


class AdapterContainer(containers.DeclarativeContainer):
    db_session = providers.Dependency()

    account_repository = providers.Factory(
        AccountRepository,
        db=db_session,
    )

    access_session_repository = providers.Factory(
        AccessSessionRepository,
        db=db_session,
    )


class DomainContainer(containers.DeclarativeContainer):
    uuid_generator = providers.Dependency()
    adapter: AdapterContainer = providers.DependenciesContainer()

    account_registry = providers.Factory(
        AccountRegistry,
        id_generator=uuid_generator,
        account_repository=adapter.account_repository,
    )

    authenticator = providers.Factory(
        Authenticator,
        account_repository=adapter.account_repository,
    )

    authorizer = providers.Factory(
        Authorizer,
        id_generator=uuid_generator,
        authenticator=authenticator,
        access_session_repository=adapter.access_session_repository,
        access_token_expires_in=settings.access_token_expires_in,
    )


class HandlerContainer(containers.DeclarativeContainer):
    domain: DomainContainer = providers.DependenciesContainer()

    sign_up_handler = providers.Factory(
        SignUpHandler,
        account_registry=domain.account_registry,
    )

    sign_in_handler = providers.Factory(
        SignInHandler,
        authorizer=domain.authorizer,
    )


class AccountContainer(containers.DeclarativeContainer):
    uuid_generator = providers.Dependency()
    db_session = providers.Dependency()

    adapter = providers.Container(
        AdapterContainer,
        db_session=db_session,
    )

    domain = providers.Container(
        DomainContainer,
        uuid_generator=uuid_generator,
        adapter=adapter,
    )

    handler = providers.Container(
        HandlerContainer,
        domain=domain,
    )
