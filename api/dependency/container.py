import uuid

from dependency_injector import containers, providers
from api.database import connect_db
from api.account.dependency import AccountContainer


MODULES = [
    "api.account.entrypoint.api",
    "api.permission",
]


def generate_uuid() -> str:
    return uuid.uuid4().hex


class ApplicationContainer(containers.DeclarativeContainer):
    db_session = providers.Singleton(connect_db)
    uuid_generator = providers.Object(generate_uuid)

    account = providers.Container(
        AccountContainer,
        uuid_generator=uuid_generator,
        db_session=db_session,
    )


application_container = ApplicationContainer()
application_container.wire(modules=MODULES)
