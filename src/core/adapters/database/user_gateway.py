from collections.abc import Iterable
from pathlib import Path
from typing import Any, Unpack

from sqlspec import SQLSpec
from sqlspec.adapters.psycopg import PsycopgAsyncDriver
from sqlspec.exceptions import NotFoundError

from core.application.common.database import (
    MultipleUsersFilters,
    UserDBGatewayI,
    UserFilters,
)
from core.application.common.database.user_gateway import UserNotFoundError
from core.domain.models import DummyUser, RealUser, User


def load_users_sql(spec: SQLSpec) -> None:
    path = Path(__file__).parent / "user_queries.sql"
    spec.load_sql_files(path)


class UserDBGateway(UserDBGatewayI):
    def __init__(self, spec: SQLSpec, driver: PsycopgAsyncDriver) -> None:
        self.spec = spec
        self.driver = driver

    async def select(self, **filters: Unpack[UserFilters]) -> User:
        query = self.spec.get_sql("select_user")
        if "id" in filters:
            query = query.where_eq("id", filters["id"])

        try:
            answer = await self.driver.select_one(query)
        except NotFoundError as err:
            raise UserNotFoundError from err

        return _map_user(answer)

    async def select_many(
        self, **filters: Unpack[MultipleUsersFilters]
    ) -> tuple[User, ...]:
        query = self.spec.get_sql("select_user")

        if "ids" in filters:
            query = query.where_in("id", filters["ids"])

        answer = await self.driver.select(query)
        return tuple(_map_user(row) for row in answer)

    async def upsert(self, user: User) -> None:
        query = self.spec.get_sql("upsert_user")

        await self.driver.execute(query, id=user.id, nickname=user.nickname)

    async def bulk_upsert(self, users: Iterable[User]) -> None:
        query = self.spec.get_sql("upsert_user")
        await self.driver.execute_many(
            query,
            tuple(
                {"id": user.id, "nickname": user.nickname} for user in users
            ),
        )


def _map_user(row: dict[str, Any]) -> User:
    if row["is_real"]:
        return RealUser(row["id"], row["nickname"])
    return DummyUser(row["id"], row["nickname"])
