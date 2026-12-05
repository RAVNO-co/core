from typing import cast
from unittest.mock import Mock

import pytest
from langchain.messages import ToolMessage

from core.adapters.agent.tools import (
    create_append_item_tool,
    create_assign_consumption_tool,
    create_assign_payment_tool,
    create_remove_item_tool,
    create_show_receipt_tool,
    create_unassign_consumption_tool,
    create_unassign_payment_tool,
)
from core.adapters.agent.tools.base import (
    SUCCESS_MESSAGE_TEXT,
    ModifyReceiptRuntime,
)
from core.domain.models import Receipt
from core.domain.services import CreateLineItem
from core.domain.value_objects import Amount
from tests.mocks import LineItemData, LineItemDataFactory, LineItemFactory


@pytest.fixture
def runtime() -> ModifyReceiptRuntime:
    return Mock()


def test_append_item_tool(
    tool_runtime: ModifyReceiptRuntime, line_item_data: LineItemData
) -> None:
    command = create_append_item_tool(CreateLineItem()).invoke(
        {
            "runtime": tool_runtime,
            "name": line_item_data["name"],
            "total_amount": line_item_data["total_amount"].as_decimal(),
            "price": line_item_data["price"].as_decimal(),
        }
    )
    assert isinstance(command.update["messages"][-1], ToolMessage)
    assert command.update["messages"][-1].text == SUCCESS_MESSAGE_TEXT


def test_remove_item_tool(
    tool_runtime: ModifyReceiptRuntime,
    receipt: Receipt,
    line_item_factory: LineItemFactory,
) -> None:
    line_item = line_item_factory(consumptions={}, payments={})
    receipt.append_item(line_item)

    command = create_remove_item_tool().invoke(
        {
            "runtime": tool_runtime,
            "item": line_item.id,
            "amount": cast(Amount, line_item.free_amount).as_decimal(),
        }
    )

    assert isinstance(command.update["messages"][-1], ToolMessage)
    assert command.update["messages"][-1].text == SUCCESS_MESSAGE_TEXT


def test_show_receipt_tool(tool_runtime: ModifyReceiptRuntime) -> None:
    command = create_show_receipt_tool().invoke(
        {
            "runtime": tool_runtime,
        }
    )

    assert isinstance(command.update["messages"][-1], ToolMessage)


def test_assign_payment_tool(
    tool_runtime: ModifyReceiptRuntime,
    receipt: Receipt,
    line_item_factory: LineItemFactory,
) -> None:
    line_item = line_item_factory(
        consumptions={},
        payments={},
    )
    receipt.append_item(line_item)

    command = create_assign_payment_tool().invoke(
        {
            "runtime": tool_runtime,
            "item": line_item.id,
            "amount": cast(Amount, line_item.free_amount).as_decimal(),
            "user_id": receipt.author_id,
        }
    )

    assert isinstance(command.update["messages"][-1], ToolMessage)
    assert command.update["messages"][-1].text == SUCCESS_MESSAGE_TEXT


def test_assign_consumption_tool(
    tool_runtime: ModifyReceiptRuntime,
    receipt: Receipt,
    line_item_factory: LineItemFactory,
) -> None:
    line_item = line_item_factory(
        consumptions={},
        payments={},
    )
    receipt.append_item(line_item)

    command = create_assign_consumption_tool().invoke(
        {
            "runtime": tool_runtime,
            "item": line_item.id,
            "amount": cast(Amount, line_item.free_amount).as_decimal(),
            "user_id": receipt.author_id,
        }
    )

    assert isinstance(command.update["messages"][-1], ToolMessage)
    assert command.update["messages"][-1].text == SUCCESS_MESSAGE_TEXT


def test_unassign_payment_tool(
    tool_runtime: ModifyReceiptRuntime,
    receipt: Receipt,
    line_item_factory: LineItemFactory,
) -> None:
    line_item = line_item_factory(
        consumptions={},
        payments={},
    )
    amount = cast(Amount, line_item.free_amount)
    receipt.append_item(line_item)
    receipt.assign_payment(line_item.id, receipt.author_id, amount)

    command = create_unassign_payment_tool().invoke(
        {
            "runtime": tool_runtime,
            "item": line_item.id,
            "amount": amount.as_decimal(),
            "user_id": receipt.author_id,
        }
    )

    assert isinstance(command.update["messages"][-1], ToolMessage)
    assert command.update["messages"][-1].text == SUCCESS_MESSAGE_TEXT


def test_unassign_consumption_tool(
    tool_runtime: ModifyReceiptRuntime,
    receipt: Receipt,
    line_item_factory: LineItemFactory,
) -> None:
    line_item = line_item_factory(
        consumptions={},
        payments={},
    )
    amount = cast(Amount, line_item.free_amount)
    receipt.append_item(line_item)
    receipt.assign_consumption(line_item.id, receipt.author_id, amount)
    command = create_unassign_consumption_tool().invoke(
        {
            "runtime": tool_runtime,
            "item": line_item.id,
            "amount": amount.as_decimal(),
            "user_id": receipt.author_id,
        }
    )

    assert isinstance(command.update["messages"][-1], ToolMessage)
    assert command.update["messages"][-1].text == SUCCESS_MESSAGE_TEXT


def test_base_tool_error_message_generation(
    tool_runtime: ModifyReceiptRuntime,
    line_item_data_factory: LineItemDataFactory,
) -> None:
    line_item = line_item_data_factory(consumptions={}, payments={})

    command = create_remove_item_tool().invoke(
        {
            "runtime": tool_runtime,
            "item": line_item["id"],
            "amount": line_item["total_amount"].as_decimal(),
        }
    )

    assert isinstance(command.update["messages"][-1], ToolMessage)
    assert command.update["messages"][-1].text != SUCCESS_MESSAGE_TEXT
