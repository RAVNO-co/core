import uuid
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from random import choice, randint

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_openrouter import ChatOpenRouter
from pydantic.dataclasses import dataclass

from core.domain.models import LineItem, Receipt
from core.domain.models.user import DummyUser, User
from core.domain.value_objects import (
    Amount,
    LineItemID,
    LineItemName,
    Money,
    ReceiptID,
    ReceiptTitle,
    UserID,
    UserNickname,
)
from metrics.dataset_generation.texts import PROMPT_TEMPLATE


@dataclass(frozen=True)
class TestItem:
    """Item used for testing receipt-splitting model"""

    id: int
    target: Receipt
    bill: Bill
    user_message: str
    participants: list[User]


@dataclass(frozen=True)
class Bill:
    """Bill that party was given"""

    lines: list[LineItem]


@dataclass(frozen=True)
class Menu:
    """Initial menu of restuarant"""

    positions: list[Position]


@dataclass(frozen=True)
class Position:
    """Menu containment"""

    name: str
    price: int


BASE_DIR = Path(__file__).resolve().parent


class TestCreator:
    def __init__(
        self,
        variant_target_meals: list[str],
        variant_target_names: list[str],
        client: ChatOpenRouter,
        prompt_template: str = PROMPT_TEMPLATE,
    ) -> None:
        self.variant_target_meals = variant_target_meals
        self.variant_target_names = variant_target_names
        self.prompt_template = prompt_template
        self.model = create_agent(client)

    def generate_test_item(self, test_id: int) -> TestItem:
        menu = self._create_menu()
        users = self._create_participants(randint(1, 10))
        target = self._create_target(menu, users)
        users_mapping = self._build_users_mapping(users)
        return TestItem(
            id=test_id,
            target=target,
            bill=self._make_bill(target),
            user_message=self.model.invoke(
                {
                    "messages": [
                        HumanMessage(
                            content=self._target_to_prompt(
                                target, users_mapping
                            )
                        )
                    ]
                }
            )["messages"][-1].content,
            participants=users,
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
    def _create_target(menu: Menu, users: list[User]) -> Receipt:
        participant_ids: set[UserID] = set()
        items: dict[LineItemID, LineItem] = {}

        for user in users:
            meals = [
                LineItem(
                    id=LineItemID(uuid.uuid4()),
                    name=LineItemName(pos.name),
                    total_amount=Amount(value=Decimal(randint(10, 30)) / 10),
                    price=Money(Decimal(pos.price)),
                )
                for pos in (
                    choice(menu.positions) for _ in range(randint(1, 5))
                )
            ]
            for meal in meals:
                items[meal.id] = meal
                meal.add_consumption(user.id, meal.total_amount)
            participant_ids.add(user.id)

        return Receipt(
            participant_ids=participant_ids,
            id=ReceiptID(uuid.uuid4()),
            created_at=datetime.now(UTC),
            title=ReceiptTitle("123"),
            author_id=users[0].id,
            _items=items,
        )

    @staticmethod
    def _build_users_mapping(users: list[User]) -> dict[UserID, str]:
        return {user.id: user.nickname for user in users}

    @staticmethod
    def _make_bill(target: Receipt) -> Bill:

        return Bill(lines=[*target.items])

    def _target_to_prompt(
        self, target: Receipt, user_mapping: dict[UserID, str]
    ) -> str:
        lines: list[str] = []

        for i, item in enumerate(target.items, start=1):
            meals_list = ", ".join(item.name) if item else "ничего"

            for user_id in item.consumptions:
                user_name = user_mapping[user_id]
                lines.append(f"{i}. {user_name} ел: {meals_list}")

        return self.prompt_template.format(lines="\n".join(lines))
