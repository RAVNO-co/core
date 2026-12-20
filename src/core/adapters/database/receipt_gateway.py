from collections.abc import Sequence
from typing import Unpack

from sqlspec import SQLSpec
from sqlspec.adapters.psycopg import PsycopgAsyncDriver

from core.application.common.database import (
    ReceiptDBGatewayI,
    ReceiptFilters,
)
from core.application.common.database.receipt_gateway import ManyReceiptFilters
from core.domain.models import Receipt
from core.domain.value_objects import ReceiptID


class ReceiptDBGateway(ReceiptDBGatewayI):
    def __init__(self, spec: SQLSpec, driver: PsycopgAsyncDriver) -> None:
        self.spec = spec
        self.driver = driver

    async def select(self, **filters: Unpack[ReceiptFilters]) -> Receipt: ...

    async def select_many(
        self,
        limit: int,
        cursor: ReceiptID | None = None,
        **filters: Unpack[ManyReceiptFilters],
    ) -> Sequence[Receipt]: ...

    async def upsert(self, receipt: Receipt) -> None: ...
