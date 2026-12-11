import random
import uuid
from decimal import Decimal
from pathlib import Path

from pydantic.dataclasses import dataclass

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

        users = self._create_participants(random.randint(1, 10))
        payments = self._create_payments(menu, users)
        consumptions = self._create_consumptions(payments, users)

        return TestInputDTO(
            users=users, consumptions=consumptions, payments=payments
        )

    def _create_menu(self) -> Menu:
        return Menu(
            positions=[
                Position(name=meal, price=random.randint(100, 1000))
                for meal in self.variant_target_meals
            ]
        )

    def _create_participants(self, users_count: int) -> list[User]:
        users: list[User] = []
        for _ in range(users_count):
            user_name = random.choice(self.variant_target_names)
            user_id = uuid.uuid4()
            users.append(
                DummyUser(id=UserID(user_id), nickname=UserNickname(user_name))
            )
        return users

    @staticmethod
    def _create_payments(menu: Menu, users: list[User]) -> PaymentTable:
        payments: PaymentTable = PaymentTable({})

        for user in users:
            items = [
                SettlementItem(
                    name=LineItemName(pos.name),
                    amount=Amount(Decimal(random.randint(5, 30)) / 10),
                    price=Money(Decimal(pos.price)),
                )
                for pos in (random.choice(menu.positions) for _ in range(1, 5))
            ]
            payments[user.id] = Settlement(items=items)

        return payments

    @staticmethod
    def _create_consumptions(
        payments: PaymentTable, users: list[User]
    ) -> ConsumptionTable:
        items_by_user: dict[UserID, list[SettlementItem]] = {
            user.id: [] for user in users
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

                    items_by_user[consumer.id].append(
                        SettlementItem(
                            name=item.name,
                            amount=portion,
                            price=item.price,
                        )
                    )

                items_by_user[consumers[-1].id].append(
                    SettlementItem(
                        name=item.name,
                        amount=remaining,
                        price=item.price,
                    )
                )

        return ConsumptionTable(
            {
                user_id: Settlement(items=tuple(items))
                for user_id, items in items_by_user.items()
            }
        )

    @staticmethod
    def _build_users_mapping(users: list[User]) -> dict[UserID, str]:
        return {user.id: user.nickname for user in users}
