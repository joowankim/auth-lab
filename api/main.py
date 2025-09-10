from fastapi import FastAPI

from api.account.entrypoint.api import router as account_router


def register_routers(app: FastAPI) -> None:
    app.include_router(account_router)


def create_app() -> FastAPI:
    _app = FastAPI()
    register_routers(_app)
    return _app


app = create_app()


@app.get("/health-check")
async def health_check():
    return {"status": "ok"}
