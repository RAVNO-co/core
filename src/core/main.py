import asyncio

from core.application.common.database import (
    ReceiptDBGatewayI,
    TransactionManagerI,
    UserDBGatewayI,
)
from core.di import container
from core.domain.services import CreateRealUser, CreateReceipt


async def run() -> None:
    author = CreateRealUser()("Матвей")
    receipt = CreateReceipt()(author, "Пиво")
    async with container() as session_container:
        user_gateway = await session_container.get(UserDBGatewayI)
        receipt_gateway = await session_container.get(ReceiptDBGatewayI)
        transaction_manager = await session_container.get(TransactionManagerI)

        async with transaction_manager:
            await user_gateway.upsert(author)
            await receipt_gateway.upsert(receipt)
        print(await receipt_gateway.select_many(10))


asyncio.run(run())
