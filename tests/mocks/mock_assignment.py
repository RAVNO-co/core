from collections.abc import Callable
from typing import Any, Protocol, TypedDict, Unpack

import pytest
from mimesis import Field, Schema
from mimesis.types import JSON

from core.domain.value_objects import Amount, UserID

DEFAULT_MAX_AMOUNT = 1500.0


class AssignmentData(TypedDict, total=False):
    user_id: UserID
    amount: Amount


class AssignmentDataFactory(Protocol):
    def __call__(
        self,
        max_amount: float | Amount = DEFAULT_MAX_AMOUNT,
        **fields: Unpack[AssignmentData],
    ) -> AssignmentData: ...


def assignment_schema_factory(
    field: Field, max_amount: float | Amount = DEFAULT_MAX_AMOUNT
) -> Callable[..., JSON]:
    def schema() -> dict[str, Any]:
        minimum = 0.01
        if isinstance(max_amount, Amount):
            reduced_max = float(max_amount.as_decimal())
        else:
            reduced_max = max_amount
        maximum = float(reduced_max) - minimum  # exclude max value from range
        return {
            "user_id": UserID(field("uuid_object")),
            "amount": Amount(
                field(
                    "price",
                    minimum=minimum,
                    maximum=maximum,
                    as_decimal=True,
                )
            ),
        }

    return schema


@pytest.fixture(scope="session")
def assignment_data_factory(mimesis_field: Field) -> AssignmentDataFactory:
    def factory(
        max_amount: float | Amount = DEFAULT_MAX_AMOUNT,
        **fields: Unpack[AssignmentData],
    ) -> AssignmentData:
        schema = Schema(
            assignment_schema_factory(mimesis_field, max_amount),
            iterations=1,
        )
        return {**schema.create()[0], **fields}  # type:ignore[typeddict-item]

    return factory


@pytest.fixture
def assignment_data(
    assignment_data_factory: AssignmentDataFactory,
) -> AssignmentData:
    return assignment_data_factory()
