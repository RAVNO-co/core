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
from metrics.dataset_generation.texts import PROMPT_TEMPLATE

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
        variant_target_meals: list[str],
        variant_target_names: list[str],
        prompt_template: str = PROMPT_TEMPLATE,
    ) -> None:
        self.variant_target_meals = variant_target_meals
        self.variant_target_names = variant_target_names
        self.prompt_template = prompt_template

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
                for meal in self.variant_target_meals
            ]
        )

    def _create_usernames(self, users_count: int) -> list[UserNickname]:
        return [
            UserNickname(username)
            for username in random.sample(
                self.variant_target_names, k=users_count
            )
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
                    amount=Amount(Decimal(random.randint(5, 30)) / 10),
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

        for payer_settlement in payments.values():
            for item in payer_settlement.items:
                remaining = item.amount

                consumers = random.sample(
                    users,
                    k=random.randint(1, len(users)),
                )

                for consumer in consumers[:-1]:
                    portion = remaining * Amount(random.random())
                    remaining -= portion

                    items_by_user[consumer].append(
                        SettlementItem(
                            name=item.name,
                            amount=portion,
                            price=item.price,
                        )
                    )

                items_by_user[consumers[-1]].append(
                    SettlementItem(
                        name=item.name,
                        amount=remaining,
                        price=item.price,
                    )
                )

        return ConsumptionNameTable(
            {
                username: Settlement(items=tuple(items))
                for username, items in items_by_user.items()
            }
        )
