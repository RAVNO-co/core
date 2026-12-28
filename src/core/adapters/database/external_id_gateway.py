from pathlib import Path
from typing import Any

from sqlglot.expressions.properties import UniqueKeyProperty
from sqlspec import SQLSpec
from sqlspec.adapters.psycopg import PsycopgAsyncDriver
from sqlspec.exceptions import NotFoundError, UniqueViolationError

from core.application.common.database import (
    ExternalIDAlreadyExistsError,
    ExternalIDDBGatewayI,
    ExternalIDNotFoundError,
)
from core.domain.value_objects import ExternalID, UserID


def load_external_ids_sql(spec: SQLSpec) -> None:
    path = Path(__file__).parent / "external_id_queries.sql"
    spec.load_sql_files(path)


class ExternalIDDBGateway(ExternalIDDBGatewayI):
    def __init__(self, spec: SQLSpec, driver: PsycopgAsyncDriver) -> None:
        self.spec = spec
        self.driver = driver

    async def fetch_user_id(self, external_id: ExternalID) -> UserID:
        query = (
            self.spec.get_sql("fetch_user_id")
            .where_eq("id", external_id.id)
            .where_eq("provider", external_id.provider)
        )

        try:
            user_id = await self.driver.select_value(query)
        except NotFoundError as err:
            raise ExternalIDNotFoundError from err

        return UserID(user_id)

    async def insert(self, user_id: UserID, external_id: ExternalID) -> None:
        query = self.spec.get_sql("insert_external_id")
        try:
            await self.driver.execute(
                query,
                user_id=user_id,
                provider=external_id.provider,
                id=external_id.id,
            )
        except UniqueViolationError as err:
            raise ExternalIDAlreadyExistsError from err
