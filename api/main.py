from fastapi import FastAPI

from api.account.entrypoint.api import router as account_router
from api.dependency.container import application_container

def route_app(app: FastAPI) -> None:
    app.include_router(account_router)


def create_app() -> FastAPI:
    app = FastAPI()
    app.container = application_container
    route_app(app)
    return app

app = create_app()


@app.get("/health-check")
async def health_check():
    return {"status": "ok"}
