import asyncio
from uuid import uuid4

from core.application.common.database import (
    ExternalIDDBGatewayI,
    ReceiptDBGatewayI,
    TransactionManagerI,
    UserDBGatewayI,
)
from core.di import container
from core.domain.services import CreateRealUser, CreateReceipt
from core.domain.value_objects import ExternalID, IntegrationProvider


async def run() -> None:
    author = CreateRealUser()("Матвей")
    external_id = ExternalID(id=uuid4(), provider=IntegrationProvider.MAX)
    receipt = CreateReceipt()(author, "Пиво")
    async with container() as session_container:
        user_gateway = await session_container.get(UserDBGatewayI)
        external_id_gateway = await session_container.get(ExternalIDDBGatewayI)
        receipt_gateway = await session_container.get(ReceiptDBGatewayI)
        transaction_manager = await session_container.get(TransactionManagerI)

        async with transaction_manager:
            async with transaction_manager:
                await user_gateway.upsert(author)
                await external_id_gateway.insert(author.id, external_id)
        print(await receipt_gateway.select_many(10))


asyncio.run(run())
