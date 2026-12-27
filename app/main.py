from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health, v1
from app.config.settings import Settings, get_settings
from app.db.session import create_db_resources


def create_app(app_settings: Settings | None = None) -> FastAPI:
    settings = app_settings if app_settings is not None else get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        engine, session_factory = create_db_resources(
            settings.database_url, echo=settings.debug
        )
        app.state.db_session_factory = session_factory

        try:
            yield
        finally:
            await engine.dispose()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )
    app.include_router(health.router)
    app.include_router(v1.api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
