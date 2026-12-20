from collections.abc import AsyncIterator

from dishka import Provider, Scope, provide
from sqlspec import SQLSpec
from sqlspec.adapters.psycopg import (
    PsycopgAsyncConfig,
    PsycopgAsyncDriver,
)

from core.adapters.database.transaction_manager import TransactionManager
from core.adapters.database.user_gateway import UserDBGateway, load_users_sql
from core.application.common.database import (
    TransactionManagerI,
    UserDBGatewayI,
)
from core.settings import DatabaseSettings


class DatabaseProvider(Provider):
    scope = Scope.REQUEST

    user_db_gateway = provide(UserDBGateway, provides=UserDBGatewayI)
    transaction_manager = provide(
        TransactionManager, provides=TransactionManagerI
    )

    @provide
    @staticmethod
    async def get_driver(
        spec: SQLSpec,
        config: PsycopgAsyncConfig,
    ) -> AsyncIterator[PsycopgAsyncDriver]:
        async with spec.provide_session(config) as driver:
            # TODO(beavernotacat): https://github.com/RAVNO-co/core/issues/99
            yield driver  # ruff: ignore[yield-in-context-manager-in-async-generator]

    @provide(scope=Scope.APP)
    @staticmethod
    async def get_spec(config: PsycopgAsyncConfig) -> SQLSpec:
        spec = SQLSpec()
        spec.add_config(config)

        load_users_sql(spec)

        return spec

    @provide(scope=Scope.APP)
    @staticmethod
    async def get_config(
        settings: DatabaseSettings,
    ) -> AsyncIterator[PsycopgAsyncConfig]:
        spec = SQLSpec()

        load_users_sql(spec)

        config = PsycopgAsyncConfig(
            connection_config={
                "dsn": str(settings.DSN),
            },
            # We are relying on external pgbouncer
            driver_features={"enable_pooling": False},
        )
        try:
            yield config
        finally:
            await config.close_pool()
