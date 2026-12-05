from typing import Unpack

from core.domain.models.line_item import LineItem
from tests.mocks import LineItemData


def assert_merged_line_items(
    initial: LineItem, base: LineItem, to_merge: LineItem
) -> None:
    assert base.id == initial.id
    assert base.name == initial.name
    assert base.price == initial.price
    assert base.total_amount == initial.total_amount + to_merge.total_amount

    for user_id in base.payments:
        assert base.payments[user_id] == (
            initial.payments.get(user_id, 0)
            + to_merge.payments.get(user_id, 0)
        )

    for user_id in base.consumptions:
        assert base.consumptions[user_id] == (
            initial.consumptions.get(user_id, 0)
            + to_merge.consumptions.get(user_id, 0)
        )


def assert_compare_line_items(
    initial: LineItem, other: LineItem, **other_rewrites: Unpack[LineItemData]
) -> None:
    assert initial.id == other_rewrites.get("id", other.id)
    assert initial.name == other_rewrites.get("name", other.name)
    assert initial.price == other_rewrites.get("price", other.price)
    assert initial.total_amount == other_rewrites.get(
        "total_amount", other.total_amount
    )

    for user_id in initial.payments:
        assert (
            initial.payments[user_id]
            == other_rewrites.get("payments", other.payments)[user_id]
        )
    for user_id in initial.consumptions:
        assert (
            initial.consumptions[user_id]
            == other_rewrites.get("consumptions", other.consumptions)[user_id]
        )
