from collections.abc import Sequence
from decimal import Decimal
from pathlib import Path
from typing import Any, TypedDict, Unpack
from uuid import UUID

from psycopg.types.json import Jsonb
from sqlspec import SQLSpec, StatementStack
from sqlspec.adapters.psycopg import PsycopgAsyncDriver
from sqlspec.exceptions import NotFoundError

from core.application.common.database import (
    ReceiptDBGatewayI,
    ReceiptFilters,
    ReceiptNotFoundError,
)
from core.application.common.database.receipt_gateway import ManyReceiptFilters
from core.domain.models import LineItem, Receipt
from core.domain.value_objects import (
    Amount,
    AssignmentKind,
    LineItemID,
    LineItemName,
    Money,
    ReceiptID,
    UserID,
)


def load_receipts_sql(spec: SQLSpec) -> None:
    path = Path(__file__).parent / "receipt_queries.sql"
    spec.load_sql_files(path)


class ReceiptDBGateway(ReceiptDBGatewayI):
    def __init__(self, spec: SQLSpec, driver: PsycopgAsyncDriver) -> None:
        self.spec = spec
        self.driver = driver

    async def select(self, **filters: Unpack[ReceiptFilters]) -> Receipt:
        query = self.spec.get_sql("select_receipt")
        if "id" in filters:
            query = query.where_eq("id", filters["id"])

        try:
            answer = await self.driver.select_one(query)
        except NotFoundError as err:
            raise ReceiptNotFoundError from err

        return _map_receipt(answer)

    async def select_many(
        self,
        limit: int,
        cursor: ReceiptID | None = None,
        **filters: Unpack[ManyReceiptFilters],
    ) -> Sequence[Receipt]:
        query = self.spec.get_sql("select_receipt")
        if "participant_ids" in filters:
            query = query.where_in(
                "receipt_participant_filter.user_id",
                filters["participant_ids"],
            )

        if cursor is not None:
            query = query.where_gt("id", cursor)
        query = query.limit(limit)

        answer = await self.driver.select(query)
        return tuple(_map_receipt(row) for row in answer)

    async def upsert(self, receipt: Receipt) -> None:
        stack = (
            StatementStack()
            .push_execute(
                self.spec.get_sql("upsert_receipt"),
                id=receipt.id,
                title=receipt.title,
                created_at=receipt.created_at,
            )
            .push_execute(
                self.spec.get_sql("merge_participants"),
                receipt_id=receipt.id,
                participants=Jsonb(_construct_participants_parameter(receipt)),
            )
            .push_execute(
                self.spec.get_sql("merge_line_items"),
                receipt_id=receipt.id,
                line_items=Jsonb(_construct_line_items_parameter(receipt)),
            )
            .push_execute(
                self.spec.get_sql("merge_assignments"),
                assignments=Jsonb(_construct_assignments_parameter(receipt)),
                line_items_ids=_construct_line_items_ids_parameter(receipt),
            )
        )

        await self.driver.execute_stack(stack)


def _map_receipt(row: dict[str, Any]) -> Receipt:
    receipt = Receipt(
        id=row["id"],
        title=row["title"],
        owner_id=row["owner_id"],
        created_at=row["created_at"],
        participant_ids=set(row["participant_ids"]),
        _items={},
    )
    for item_data in row["line_items"] or ():
        item = LineItem(
            id=LineItemID(UUID(item_data["id"])),
            name=item_data["name"],
            total_amount=Amount(
                _decimal_from_database(item_data["total_amount"])
            ),
            unit_price=Money(_decimal_from_database(item_data["unit_price"])),
        )
        receipt.append_item(item)
        for assignment_data in item_data["assignments"] or ():
            assignment_kwargs = {
                "line_item_id": item.id,
                "user_id": UserID(UUID(assignment_data["user_id"])),
                "amount": Amount(
                    _decimal_from_database(assignment_data["amount"])
                ),
            }
            if assignment_data["kind"] == "consumer":
                receipt.assign_consumption(**assignment_kwargs)
            else:
                receipt.assign_payment(**assignment_kwargs)

    return receipt


# TODO: add msgspec serialisation
def _decimal_from_database(value: Decimal | float | int | str) -> Decimal:
    return value if isinstance(value, Decimal) else Decimal(str(value))


class _ParticipantsParamaters(TypedDict):
    user_id: UserID
    is_owner: bool


class _LineItemsParamaters(TypedDict):
    id: LineItemID
    name: LineItemName
    unit_price: Decimal
    total_amount: Decimal


class _AssignmentsParamaters(TypedDict):
    line_item_id: LineItemID
    user_id: UserID
    kind: AssignmentKind
    amount: Decimal


def _construct_participants_parameter(
    receipt: Receipt,
) -> tuple[_ParticipantsParamaters, ...]:
    return tuple(
        {"user_id": user_id, "is_owner": user_id == receipt.owner_id}
        for user_id in receipt.participant_ids
    )


def _construct_line_items_parameter(
    receipt: Receipt,
) -> tuple[_LineItemsParamaters, ...]:
    return tuple(
        {
            "id": line_item.id,
            "name": line_item.name,
            "total_amount": line_item.total_amount.as_decimal(),
            "unit_price": line_item.unit_price.as_decimal(),
        }
        for line_item in receipt.items
    )


def _construct_assignments_parameter(
    receipt: Receipt,
) -> list[_AssignmentsParamaters]:
    assignments = []

    for line_item in receipt.items:
        assignments.extend(
            {
                "kind": AssignmentKind.CONSUMER,
                "line_item_id": line_item.id,
                "user_id": user_id,
                "amount": amount.as_decimal(),
            }
            for user_id, amount in line_item.consumptions.items()
        )
        assignments.extend(
            {
                "kind": AssignmentKind.PAYER,
                "line_item_id": line_item.id,
                "user_id": user_id,
                "amount": amount.as_decimal(),
            }
            for user_id, amount in line_item.payments.items()
        )

    return assignments


def _construct_line_items_ids_parameter(
    receipt: Receipt,
) -> list[LineItemID]:

    return [line_item.id for line_item in receipt.items]
