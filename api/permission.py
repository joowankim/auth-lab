from typing import Annotated

from dependency_injector.wiring import inject, Provide
from fastapi import Depends, Header

from api import exceptions
from api.account.adapter.repository import AccessSessionRepository
from api.account.domain.model import AccessSession
from api.dependency.container import ApplicationContainer
from api.security import verify_access_token


@inject
def get_current_session(
    access_session_repository: Annotated[
        AccessSessionRepository,
        Depends(
            Provide[ApplicationContainer.account.adapter.access_session_repository]
        ),
    ],
    authorization: Annotated[str | None, Header()] = None,
) -> AccessSession:
    if not authorization:
        raise exceptions.UnauthorizedError("Authentication is required")

    try:
        account_id = verify_access_token(authorization)
    except Exception:
        raise exceptions.UnauthorizedError("Invalid access token")
    with access_session_repository.transaction():
        access_session = access_session_repository.find_by_account_id(account_id)
    if access_session is None:
        raise exceptions.UnauthorizedError("Session is expired")
    if access_session.is_expired:
        raise exceptions.UnauthorizedError("Session is expired")
    return access_session
