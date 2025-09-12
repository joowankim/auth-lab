import http
from collections.abc import Callable, Awaitable
from fastapi import Request
from starlette.responses import JSONResponse


class AuthLabError(Exception):
    """Custom exception for authentication errors in the lab environment."""

    pass


class DuplicatedError(AuthLabError):
    """Exception raised for duplicated entries."""

    pass


class NotFoundError(AuthLabError):
    """Exception raised when a resource is not found."""

    pass


class UnauthorizedError(AuthLabError):
    """Exception raised for unauthorized access."""

    pass


def exception_handler_factory(
    status_code: int, error_code: str, detail: str
) -> Callable[[Request, AuthLabError], Awaitable[JSONResponse]]:
    async def handler(request: Request, exc: AuthLabError) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content={"error": error_code, "message": str(exc), "detail": detail},
        )

    return handler


EXCEPTION_HANDLERS = {
    DuplicatedError: exception_handler_factory(
        status_code=http.HTTPStatus.CONFLICT,
        error_code="DUPLICATED_ENTITY",
        detail="The entity is already registered",
    ),
    UnauthorizedError: exception_handler_factory(
        status_code=http.HTTPStatus.UNAUTHORIZED,
        error_code="UNAUTHORIZED",
        detail="Authentication failed",
    ),
    NotFoundError: exception_handler_factory(
        status_code=http.HTTPStatus.NOT_FOUND,
        error_code="NOT_FOUND",
        detail="The requested resource was not found",
    ),
}
