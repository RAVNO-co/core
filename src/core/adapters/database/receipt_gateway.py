from typing import Any, Unpack

from sqlspec import SQL
from sqlspec.adapters.psycopg import PsycopgAsyncDriver

from core.application.common.database import UserDBGatewayI, UserFilters
from core.domain.models import User


class ReceiptDBGateway(UserDBGatewayI):
    def __init__(self, driver: PsycopgAsyncDriver) -> None:
        self.driver = driver

    async def fetch(self, **filters: Unpack[UserFilters]) -> User:
        query = SQL("""
            SELECT id, nickname, ANY(external_id) as is_real
            FROM users
            LEFT JOIN external_ids ON external_ids.user_id=id
            """)

        if "id" in filters:
            query = query.where_eq("id", filter["id"])

        return _map_to_user(await self.driver.select_one(query))


def _map_to_user(row: dict[str, Any]) -> User: ...
