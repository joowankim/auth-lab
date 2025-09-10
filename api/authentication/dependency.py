from dependency_injector import containers, providers


class AuthenticationContainer(containers.DeclarativeContainer):
    account_repository = providers.Dependency()
