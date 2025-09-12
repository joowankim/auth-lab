import http
from typing import Annotated

from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends

from api.account import handlers
from api.account.schema import response, command
from api.dependency.container import ApplicationContainer

router = APIRouter()


@router.post(
    "/v1/accounts",
    tags=["accounts"],
    summary="Create a new account",
    description="Create a new account with the provided email and password.",
    response_model=response.AccountId,
    status_code=http.HTTPStatus.CREATED,
    responses={
        http.HTTPStatus.CREATED.value: {
            "description": "Account created successfully",
            "content": {
                "application/json": {
                    "example": {"account_id": "test-id"},
                },
            },
        },
        http.HTTPStatus.UNPROCESSABLE_ENTITY.value: {
            "description": "Invalid input data",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid email format"},
                },
            },
        },
        http.HTTPStatus.CONFLICT.value: {
            "description": "Account with the given email already exists",
            "content": {
                "application/json": {
                    "example": {"detail": "Account with this email already exists"},
                },
            },
        },
    },
)
@inject
async def sign_up(
    cmd: command.SignUp,
    handler: Annotated[
        handlers.SignUpHandler,
        Depends(Provide[ApplicationContainer.account.handler.sign_up_handler]),
    ],
):
    return handler.handle(cmd)


@router.post(
    "/v1/accounts/sign-in",
    tags=["accounts"],
    summary="Sign in to an account",
    description="Sign in to an account with the provided email and password.",
    status_code=http.HTTPStatus.OK,
    response_model=response.AccessToken,
    responses={
        http.HTTPStatus.OK.value: {
            "description": "Sign-in successful",
            "content": {
                "application/json": {
                    "example": {"message": "Sign-in successful"},
                },
            },
        },
        http.HTTPStatus.UNAUTHORIZED.value: {
            "description": "Invalid email or password",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid email or password"},
                },
            },
        },
    },
)
@inject
async def sign_in(
    cmd: command.SignIn,
    handler: Annotated[
        handlers.SignInHandler,
        Depends(Provide[ApplicationContainer.account.handler.sign_in_handler]),
    ],
):
    return handler.handle(cmd)
