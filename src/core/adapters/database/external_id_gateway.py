from pathlib import Path
from typing import Any

from sqlspec import SQLSpec
from sqlspec.adapters.psycopg import PsycopgAsyncDriver

from core.application.common.database import (
    ExternalIDDBGatewayI,
)
from core.domain.value_objects import ExternalID, UserID


def load_users_sql(spec: SQLSpec) -> None:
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
        answer = await self.driver.select_one(query)
        return UserID(answer["user_id"])
