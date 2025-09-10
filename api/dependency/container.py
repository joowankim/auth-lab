import uuid

from dependency_injector import containers, providers


def generate_uuid() -> str:
    return uuid.uuid4().hex


class ApplicationContainer(containers.DeclarativeContainer):
    db_session = providers.Singleton(connect_db)
    uuid_generator = providers.Factory(lambda: generate_uuid)

    account = providers.Container(
        AccountContainer,
        db_session=db_session,
    )