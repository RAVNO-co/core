import uuid
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from random import choice, randint

from pydantic.dataclasses import dataclass

from core.domain.models import LineItem, Receipt
from core.domain.models.user import DummyUser, User
from core.domain.value_objects import (
    Amount,
    ConsumptionTable,
    LineItemName,
    Money,
    PaymentTable,
    Settlement,
    SettlementItem,
    UserID,
    UserNickname,
)
from metrics.dataset_generation.texts import PROMPT_TEMPLATE


@dataclass(frozen=True)
class Bill:
    """Bill that party was given"""

    lines: list[LineItem]


@dataclass(frozen=True)
class Menu:
    """Initial menu of restaurant"""

    positions: list[Position]


@dataclass(frozen=True)
class Position:
    """Menu containment"""

    name: str
    price: int


@dataclass(frozen=True)
class TestInputDTO:
    """Generated users, consumptions, payments"""

    users: list[User]
    consumptions: ConsumptionTable
    payments: PaymentTable


BASE_DIR = Path(__file__).resolve().parent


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

        users = self._create_participants(randint(1, 10))
        consumptions = self._create_consumptions(menu, users)
        payments = self._create_payments(menu, users)

        return TestInputDTO(
            users=users, consumptions=consumptions, payments=payments
        )

    def _create_menu(self) -> Menu:
        return Menu(
            positions=[
                Position(name=meal, price=randint(100, 1000))
                for meal in self.variant_target_meals
            ]
        )

    def _create_participants(self, users_count: int) -> list[User]:
        users: list[User] = []
        for _ in range(users_count):
            user_name = choice(self.variant_target_names)
            user_id = uuid.uuid4()
            users.append(
                DummyUser(id=UserID(user_id), nickname=UserNickname(user_name))
            )
        return users

    @staticmethod
    def _create_settlement_table[T: (ConsumptionTable, PaymentTable)](
        menu: Menu,
        users: list[User],
        table_type: Callable[[dict[UserID | None, Settlement]], T],
    ) -> T:
        table = table_type({})

        for user in users:
            items = [
                SettlementItem(
                    name=LineItemName(pos.name),
                    amount=Amount(Decimal(randint(5, 30)) / 10),
                    price=Money(Decimal(pos.price)),
                )
                for pos in (
                    choice(menu.positions) for _ in range(randint(1, 5))
                )
            ]
            table[user.id] = Settlement(items=items)

        return table

    def _create_consumptions(
        self, menu: Menu, users: list[User]
    ) -> ConsumptionTable:
        return self._create_settlement_table(menu, users, ConsumptionTable)

    def _create_payments(self, menu: Menu, users: list[User]) -> PaymentTable:
        return self._create_settlement_table(menu, users, PaymentTable)

    @staticmethod
    def _build_users_mapping(users: list[User]) -> dict[UserID, str]:
        return {user.id: user.nickname for user in users}

    @staticmethod
    def _make_bill(target: Receipt) -> Bill:

        return Bill(lines=[*target.items])
