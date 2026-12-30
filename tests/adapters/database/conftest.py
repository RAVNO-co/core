from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from dishka import (
    AsyncContainer,
    Provider,
    Scope,
    make_async_container,
    provide,
)
from pydantic import PostgresDsn
from pytest_databases import register_plugins
from pytest_databases.docker.postgres import PostgresService

from core.adapters.database.external_id_gateway import ExternalIDDBGateway
from core.adapters.database.receipt_gateway import ReceiptDBGateway
from core.adapters.database.transaction_manager import TransactionManager
from core.adapters.database.user_gateway import UserDBGateway
from core.di.providers import DatabaseProvider
from core.settings import DatabaseSettings

from .mocks import (
    SavedReceiptFactory,
    SavedUserFactory,
    saved_receipt_factory,
    saved_user_factory,
)

__all__ = [
    "SavedReceiptFactory",
    "SavedUserFactory",
    "saved_receipt_factory",
    "saved_user_factory",
]


def pytest_configure(config: pytest.Config) -> None:
    register_plugins(config, "postgres")


SEEDED_DATABASE_SIZE = 5


@pytest_asyncio.fixture(autouse=True, scope="session")
async def seed_database(
    saved_receipt_factory: SavedReceiptFactory,
    saved_user_factory: SavedUserFactory,
) -> None:
    for _ in range(SEEDED_DATABASE_SIZE):
        await saved_receipt_factory()
        await saved_user_factory()


@pytest.fixture(scope="session")
async def user_gateway(container: AsyncContainer) -> UserDBGateway:
    return await container.get(UserDBGateway)


@pytest.fixture(scope="session")
async def receipt_gateway(container: AsyncContainer) -> ReceiptDBGateway:
    return await container.get(ReceiptDBGateway)


@pytest.fixture(scope="session")
async def external_id_gateway(
    container: AsyncContainer,
) -> ExternalIDDBGateway:
    return await container.get(ExternalIDDBGateway)


@pytest.fixture(scope="session")
async def transaction_manager(container: AsyncContainer) -> TransactionManager:
    return await container.get(TransactionManager)


@pytest.fixture(scope="session")
async def container(
    config_provider: Provider,
) -> AsyncGenerator[AsyncContainer]:
    container = make_async_container(config_provider, DatabaseProvider())

    async with container() as request_container:
        yield request_container
    await request_container.close()


@pytest.fixture(scope="session")
def config_provider(postgres_service: PostgresService) -> Provider:
    class SettingsProvider(Provider):
        scope = Scope.APP

        @provide
        @staticmethod
        def get_database_settings() -> DatabaseSettings:
            return DatabaseSettings(DSN=PostgresDsn(postgres_service.uri))

    return SettingsProvider()
