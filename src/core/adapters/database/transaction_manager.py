from types import TracebackType
from typing import Self

from sqlspec.adapters.psycopg import PsycopgAsyncDriver

from core.application.common.database import TransactionManagerI


class TransactionManager(TransactionManagerI):
    def __init__(self, driver: PsycopgAsyncDriver) -> None:
        self.driver = driver

    async def __aenter__(self) -> Self:
        await self.driver.begin()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            await self.driver.rollback()

        await self.driver.commit()
