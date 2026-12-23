import random
from decimal import Decimal
from typing import NewType

from pydantic.dataclasses import dataclass

from core.domain.value_objects import (
    Amount,
    LineItemName,
    Money,
    Settlement,
    SettlementItem,
    UserNickname,
)

PaymentNameTable = NewType(
    "PaymentNameTable", dict[UserNickname | None, Settlement]
)
ConsumptionNameTable = NewType(
    "ConsumptionNameTable", dict[UserNickname | None, Settlement]
)


@dataclass(frozen=True)
class GoodsFixtureList:
    """Assortment of mocks"""

    items: list[GoodsFixture]


@dataclass(frozen=True)
class GoodsFixture:
    """Mock goods"""

    name: str
    price: int


@dataclass(frozen=True)
class TestInputDTO:
    """Generated users, consumptions, payments"""

    users: list[UserNickname]
    consumptions: ConsumptionNameTable
    payments: PaymentNameTable


class TestGenerator:
    def __init__(
        self,
        variant_meals: tuple[str, ...],
        variant_names: tuple[str, ...],
    ) -> None:
        self.variant_meals = variant_meals
        self.variant_names = variant_names

    def generate_test_input(self) -> TestInputDTO:
        menu = self._create_menu()

        users = self._create_usernames(random.randint(1, 10))
        payments = self._create_payments(menu, users)
        consumptions = self._create_consumptions(payments, users)

        return TestInputDTO(
            users=users, consumptions=consumptions, payments=payments
        )

    def _create_menu(self) -> GoodsFixtureList:
        return GoodsFixtureList(
            items=[
                GoodsFixture(name=meal, price=random.randint(100, 1000))
                for meal in self.variant_meals
            ]
        )

    def _create_usernames(self, users_count: int) -> list[UserNickname]:
        return [
            UserNickname(username)
            for username in random.sample(self.variant_names, k=users_count)
        ]

    @staticmethod
    def _create_payments(
        menu: GoodsFixtureList, users: list[UserNickname]
    ) -> PaymentNameTable:
        payments: PaymentNameTable = PaymentNameTable({})

        for username in users:
            items = [
                SettlementItem(
                    name=LineItemName(pos.name),
                    amount=Amount(Decimal(random.randint(5, 30)).scaleb(-1)),
                    price=Money(Decimal(pos.price)),
                )
                for pos in (random.choice(menu.items) for _ in range(1, 5))
            ]
            payments[username] = Settlement(items=items)

        return payments

    @staticmethod
    def _create_consumptions(
        payments: PaymentNameTable, users: list[UserNickname]
    ) -> ConsumptionNameTable:
        items_by_user: dict[UserNickname, list[SettlementItem]] = {
            user: [] for user in users
        }

        def _portions_per_participant(count: int) -> list[Decimal]:
            cuts = sorted(random.sample(range(1, 10), count - 1))
            cut_percentage = [0, *cuts, 10]

            return [
                Decimal(cut_percentage[i + 1] - cut_percentage[i]).scaleb(-1)
                for i in range(count)
            ]

        for payer_settlement in payments.values():
            for item in payer_settlement.items:
                whole_amount = item.amount
                participant_amount = random.randint(1, len(users))
                portions = _portions_per_participant(participant_amount)

                consumers = random.sample(
                    users,
                    k=participant_amount,
                )

                for consumer, portion in zip(consumers, portions, strict=True):
                    consumed_amount = whole_amount * Amount(portion)

                    items_by_user[consumer].append(
                        SettlementItem(
                            name=item.name,
                            amount=consumed_amount,
                            price=item.price,
                        )
                    )

        return ConsumptionNameTable(
            {
                username: Settlement(items=tuple(items))
                for username, items in items_by_user.items()
            }
        )
