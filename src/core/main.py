import asyncio

from core.application.common.database import (
    TransactionManagerI,
    UserDBGatewayI,
)
from core.di import container
from core.domain.services import CreateDummyUser
from core.domain.value_objects import UserNickname


async def run() -> None:
    user = CreateDummyUser()(UserNickname("Матвей"))
    async with container() as session_container:
        transaciton_manager = await session_container.get(TransactionManagerI)
        gateway = await session_container.get(UserDBGatewayI)

        async with transaciton_manager:
            await gateway.upsert(user)
            print(await gateway.select(id=user.id))


asyncio.run(run())
