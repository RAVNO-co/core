import asyncio

from core.application.common.database import UserDBGatewayI
from core.di import container
from core.domain.services import CreateDummyUser


async def run() -> None:
    user = CreateDummyUser()("Матвей")
    async with container() as session_container:
        gateway = await session_container.get(UserDBGatewayI)
        await gateway.upsert(user)
        print(await gateway.select(id=user.id))


asyncio.run(run())
