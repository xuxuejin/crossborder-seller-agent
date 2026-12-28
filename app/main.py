from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

# from fastapi.middleware.cors import CORSMiddleware
from app.api import health, v1
from app.config.settings import Settings, get_settings
from app.core.exceptions import unhandled_exception_handler
from app.core.logging import setup_logging
from app.db.session import create_db_resources
from app.middleware.logging_mw import RequestLoggingMiddleware


def create_app(app_settings: Settings | None = None) -> FastAPI:
    settings = app_settings if app_settings is not None else get_settings()

    setup_logging(
        level=settings.log_level,
        json_logs=True,
    )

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

    # if settings.cors_origins:
    #     app.add_middleware(
    #         CORSMiddleware,
    #         allow_origins=settings.cors_origins,
    #         allow_credentials=True,
    #         allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    #         allow_headers=["Authorization", "Content-Type"],
    #     )
    app.add_middleware(RequestLoggingMiddleware)
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.include_router(health.router)
    app.include_router(v1.api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
