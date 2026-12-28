import random
from collections.abc import AsyncGenerator
from uuid import uuid4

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
from core.domain.value_objects import (
    ExternalID,
    ExternalUserID,
    IntegrationProvider,
)
from core.settings import DatabaseSettings
from tests.mocks import RealUserFactory, ReceiptFactory


def pytest_configure(config: pytest.Config) -> None:
    register_plugins(config, "postgres")


@pytest_asyncio.fixture(autouse=True)
async def seed_datababase(
    receipt_factory: ReceiptFactory,
    real_user_factory: RealUserFactory,
    user_gateway: UserDBGateway,
    external_id_gateway: ExternalIDDBGateway,
    receipt_gateway: ReceiptDBGateway,
    transaction_manager: TransactionManager,
) -> None:
    for _ in range(5):
        receipt = receipt_factory()
        users = tuple(
            real_user_factory(id=user_id)
            for user_id in receipt.participant_ids
        )
        external_ids = tuple(
            ExternalID(
                id=ExternalUserID(uuid4()),
                provider=random.choice(tuple(IntegrationProvider)),
            )
            for _ in range(len(users))
        )

        async with transaction_manager:
            await user_gateway.bulk_upsert(users)
            for user, external_id in zip(users, external_ids, strict=True):
                await external_id_gateway.insert(user.id, external_id)
            await receipt_gateway.upsert(receipt)


@pytest_asyncio.fixture
async def user_gateway(container: AsyncContainer) -> UserDBGateway:
    return await container.get(UserDBGateway)


@pytest_asyncio.fixture
async def receipt_gateway(container: AsyncContainer) -> ReceiptDBGateway:
    return await container.get(ReceiptDBGateway)


@pytest_asyncio.fixture
async def external_id_gateway(
    container: AsyncContainer,
) -> ExternalIDDBGateway:
    return await container.get(ExternalIDDBGateway)


@pytest_asyncio.fixture
async def transaction_manager(container: AsyncContainer) -> TransactionManager:
    return await container.get(TransactionManager)


@pytest_asyncio.fixture
async def container(
    config_provider: Provider,
) -> AsyncGenerator[AsyncContainer]:
    container = make_async_container(config_provider, DatabaseProvider())

    async with container() as request_container:
        yield request_container
    await request_container.close()


@pytest.fixture
def config_provider(postgres_service: PostgresService) -> Provider:
    class SettingsProvider(Provider):
        scope = Scope.APP

        @provide
        @staticmethod
        def get_database_settings() -> DatabaseSettings:
            return DatabaseSettings(DSN=PostgresDsn(postgres_service.uri))

    return SettingsProvider()
