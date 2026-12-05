from collections.abc import Iterable
from dataclasses import dataclass
from typing import Annotated, Literal, NewType

from annotated_types import DocInfo, Gt

from .amount import Amount, Money
from .types import LineItemID, LineItemName, UserID


@dataclass(init=False, frozen=True, slots=True)
class Settlement:
    """
    Tuple of items assigned to user
    """

    def __init__(self, items: Iterable[SettlementItem]) -> None:
        object.__setattr__(self, "items", tuple(items))

    items: tuple[SettlementItem, ...]

    @property
    def total(self) -> Money | Literal[0]:
        return sum(i.price * i.amount for i in self.items)


@dataclass(frozen=True, slots=True)
class SettlementItem:
    line_item_id: LineItemID
    name: LineItemName
    amount: Annotated[Amount, DocInfo("Fraction that the user owns")]
    price: Annotated[Money, Gt(0), DocInfo("Price for one whole unit")]


PaymentTable = NewType("PaymentTable", dict[UserID | None, Settlement])
ConsumptionTable = NewType("ConsumptionTable", dict[UserID | None, Settlement])

DebtorID = UserID
PayerID = UserID
TransactionInstructions = dict[DebtorID, dict[PayerID, Money]]
