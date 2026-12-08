from copy import deepcopy

import pytest

from core.domain.exceptions import (
    LineItemNotCompatibleError,
    NegativeAssignmentError,
    OverAssignmentError,
)
from core.domain.models.line_item import LineItem
from core.domain.value_objects import Amount
from tests.domain.asserts import assert_merged_line_items
from tests.mocks import AssignmentDataFactory, LineItemFactory


@pytest.mark.parametrize(
    ("add_method", "assignments"),
    [
        pytest.param("add_consumption", "consumptions", id="consumption"),
        pytest.param("add_payment", "payments", id="payment"),
    ],
)
def test_assignment_adding(
    line_item: LineItem,
    assignment_data_factory: AssignmentDataFactory,
    add_method: str,
    assignments: str,
) -> None:
    assignment = assignment_data_factory(
        max_amount=Amount(line_item.free_amount)
    )

    getattr(line_item, add_method)(**assignment)

    assert (
        getattr(line_item, assignments)[assignment["user_id"]]
        == assignment["amount"]
    )


def test_consumption_adding(
    line_item: LineItem, assignment_data_factory: AssignmentDataFactory
) -> None:
    assignment = assignment_data_factory(
        max_amount=Amount(line_item.free_amount)
    )

    line_item.add_consumption(**assignment)

    assert (
        line_item.consumptions[assignment["user_id"]] == assignment["amount"]
    )


def test_payment_adding(
    line_item: LineItem, assignment_data_factory: AssignmentDataFactory
) -> None:
    assignment = assignment_data_factory(
        max_amount=Amount(line_item.free_amount)
    )

    line_item.add_payment(**assignment)

    assert line_item.payments[assignment["user_id"]] == assignment["amount"]


@pytest.mark.parametrize(
    ("add_method", "assignments"),
    [
        pytest.param("add_consumption", "consumptions", id="consumer"),
        pytest.param("add_payment", "payments", id="payer"),
    ],
)
def test_assignment_adding_to_existing_user(
    line_item_factory: LineItemFactory,
    assignment_data_factory: AssignmentDataFactory,
    add_method: str,
    assignments: str,
) -> None:
    line_item = line_item_factory(min_collection_lenght=1)
    user_id = next(iter(getattr(line_item, assignments)))
    assignment = assignment_data_factory(
        max_amount=Amount(line_item.free_amount),
        user_id=user_id,
    )
    future_amount = (
        getattr(line_item, assignments)[assignment["user_id"]]
        + assignment["amount"]
    )

    getattr(line_item, add_method)(**assignment)

    assert (
        getattr(line_item, assignments)[assignment["user_id"]] == future_amount
    )


@pytest.mark.parametrize(
    ("remove_method", "assignments"),
    [
        pytest.param("remove_consumption", "consumptions", id="consumption"),
        pytest.param("remove_payment", "payments", id="payment"),
    ],
)
def test_full_assignment_removing(
    line_item_factory: LineItemFactory,
    remove_method: str,
    assignments: str,
) -> None:
    line_item = line_item_factory(min_collection_lenght=1)
    user_id = next(iter(getattr(line_item, assignments)))
    amount = getattr(line_item, assignments)[user_id]

    getattr(line_item, remove_method)(user_id, amount)

    assert user_id not in getattr(line_item, assignments)


@pytest.mark.parametrize(
    ("remove_method", "assignments"),
    [
        pytest.param("remove_consumption", "consumptions", id="consumption"),
        pytest.param("remove_payment", "payments", id="payment"),
    ],
)
def test_partial_assignment_removing(
    line_item_factory: LineItemFactory,
    assignment_data_factory: AssignmentDataFactory,
    remove_method: str,
    assignments: str,
) -> None:
    line_item = line_item_factory(min_collection_lenght=1)
    user_id = next(iter(getattr(line_item, assignments)))
    assignment = assignment_data_factory(
        max_amount=getattr(line_item, assignments)[user_id],
        user_id=user_id,
    )
    future_amount = (
        getattr(line_item, assignments)[user_id] - assignment["amount"]
    )

    getattr(line_item, remove_method)(**assignment)

    assert getattr(line_item, assignments)[user_id] == future_amount


def test_passing_can_merge_check(line_item_factory: LineItemFactory) -> None:
    base = line_item_factory()
    to_merge = line_item_factory(name=base.name, price=base.unit_price)

    assert base.can_merge(to_merge)


def test_cant_merge_not_compatible_line_items(
    line_item_factory: LineItemFactory, line_item: LineItem
) -> None:
    to_merge = line_item_factory()

    assert not line_item.can_merge(to_merge)


def test_cant_merge_with_not_line_item(line_item: LineItem) -> None:
    assert not line_item.can_merge(object())


def test_merging(
    line_item_factory: LineItemFactory, line_item: LineItem
) -> None:
    base = deepcopy(line_item)
    to_merge = line_item_factory(name=base.name, price=base.unit_price)

    base += to_merge

    assert_merged_line_items(line_item, base, to_merge)


def test_incopatible_items_merging(
    line_item_factory: LineItemFactory, line_item: LineItem
) -> None:
    to_merge = line_item_factory()

    with pytest.raises(LineItemNotCompatibleError):
        line_item += to_merge


@pytest.mark.parametrize("add_method", ["add_consumption", "add_payment"])
def test_failing_overassigning_check(
    line_item: LineItem,
    assignment_data_factory: AssignmentDataFactory,
    add_method: str,
) -> None:
    assignment = assignment_data_factory()
    assignment["amount"] += line_item.total_amount

    with pytest.raises(OverAssignmentError):
        getattr(line_item, add_method)(**assignment)


@pytest.mark.parametrize(
    ("remove_method", "assignments"),
    [
        pytest.param("remove_consumption", "consumptions", id="consumption"),
        pytest.param("remove_payment", "payments", id="payment"),
    ],
)
def test_negative_assignment_check(
    line_item_factory: LineItemFactory,
    remove_method: str,
    assignments: str,
) -> None:
    line_item = line_item_factory(min_collection_lenght=1)
    user_id = next(iter(getattr(line_item, assignments)))
    amount = getattr(line_item, assignments)[user_id] + 1

    with pytest.raises(NegativeAssignmentError):
        getattr(line_item, remove_method)(user_id, amount)


@pytest.mark.parametrize(
    ("remove_method", "assignments"),
    [
        pytest.param("remove_consumer", "consumptions", id="consumer"),
        pytest.param("remove_payer", "payments", id="payer"),
    ],
)
def test_assignment_user_removing(
    line_item_factory: LineItemFactory,
    remove_method: str,
    assignments: str,
) -> None:
    line_item = line_item_factory(min_collection_lenght=1)
    user_id = next(iter(getattr(line_item, assignments)))

    getattr(line_item, remove_method)(user_id)

    assert user_id not in getattr(line_item, assignments)
