from __future__ import annotations

from fastapi import FastAPI

from life_os.api.router import router
from life_os.core.config import get_settings
from life_os.core.container import build_container
from life_os.core.logging import configure_logging


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()
    container = build_container(settings)

    app = FastAPI(title=settings.app_name)
    app.state.container = container
    app.include_router(router)
    return app


app = create_app()
