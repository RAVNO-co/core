from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import asynccontextmanager

from dishka import Provider, Scope, provide
from sqlspec import SQLSpec
from sqlspec.adapters.psycopg import (
    PsycopgAsyncConfig,
    PsycopgAsyncDriver,
)

from core.settings import DatabaseSettings


class DatabaseProvider(Provider):
    @provide(scope=Scope.REQUEST)
    @staticmethod
    @asynccontextmanager
    async def get_driver(
        app_deps: tuple[SQLSpec, PsycopgAsyncConfig],
    ) -> AsyncGenerator[PsycopgAsyncDriver]:
        spec, config = app_deps
        async with spec.provide_session(config) as driver:
            yield driver

    @provide(scope=Scope.APP)
    @staticmethod
    async def get_config(
        settings: DatabaseSettings,
    ) -> AsyncIterator[tuple[SQLSpec, PsycopgAsyncConfig]]:
        spec = SQLSpec()
        config = spec.add_config(
            PsycopgAsyncConfig(
                connection_config={
                    "dsn": str(settings.DSN),
                },
                # We are relying on external pgbouncer
                driver_features={"enable_pooling": False},
            )
        )
        try:
            yield spec, config
        finally:
            await config.close_pool()
