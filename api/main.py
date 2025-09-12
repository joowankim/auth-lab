from fastapi import FastAPI

from api.dependency.container import application_container
from api.account.entrypoint.api import router as account_router
from api.exceptions import EXCEPTION_HANDLERS


def route_app(app: FastAPI) -> None:
    app.include_router(account_router)


def register_exception_handlers(app: FastAPI) -> None:
    for exception_class, handler_func in EXCEPTION_HANDLERS.items():
        app.add_exception_handler(exception_class, handler_func)


def create_app() -> FastAPI:
    _app = FastAPI()
    _app.container = application_container
    route_app(_app)
    register_exception_handlers(_app)
    return _app


app = create_app()


@app.get("/health-check")
async def health_check():
    return {"status": "ok"}
