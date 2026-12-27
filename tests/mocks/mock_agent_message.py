from typing import Any, Protocol, TypedDict, Unpack

import pytest
from mimesis import Field, Schema
from mimesis.types import CallableSchema

from core.domain.value_objects import ReceiptID
from messages.domain.models import AgentMessage
from messages.domain.services import CreateAgentMessage
from messages.domain.value_objects import MessageID, MessageText


class AgentMessageData(TypedDict, total=False):
    id: MessageID
    text: MessageText
    receipt_id: ReceiptID


class AgentMessageDataFactory(Protocol):
    def __call__(
        self,
        **fields: Unpack[AgentMessageData],
    ) -> AgentMessageData: ...


class AgentMessageFactory(Protocol):
    def __call__(
        self,
        **fields: Unpack[AgentMessageData],
    ) -> AgentMessage: ...


def agent_message_schema_factory(field: Field) -> CallableSchema:

    def schema() -> dict[str, Any]:
        return {
            "id": MessageID(field("uuid_object")),
            "text": MessageText(field("text", quantity=1)),
            "receipt_id": ReceiptID(field("uuid_object")),
        }

    return schema


@pytest.fixture
def agent_message_data_factory(
    mimesis_field: Field,
) -> AgentMessageDataFactory:
    def factory(**fields: Unpack[AgentMessageData]) -> AgentMessageData:
        schema = Schema(
            schema=agent_message_schema_factory(mimesis_field),
            iterations=1,
        )
        return {**schema.create()[0], **fields}  # type:ignore[typeddict-item]

    return factory


@pytest.fixture
def agent_message_data(
    agent_message_data_factory: AgentMessageDataFactory,
) -> AgentMessageData:
    return agent_message_data_factory()


create_agent_message = CreateAgentMessage()


def map_mock_agent_message(data: AgentMessageData) -> AgentMessage:
    return AgentMessage(
        id=data["id"],
        text=data["text"],
        receipt_id=data["receipt_id"],
    )


@pytest.fixture
def agent_message_factory(
    agent_message_data_factory: AgentMessageDataFactory,
) -> AgentMessageFactory:
    def factory(**fields: Unpack[AgentMessageData]) -> AgentMessage:
        data = agent_message_data_factory(**fields)
        return map_mock_agent_message(data)

    return factory


@pytest.fixture
def agent_message(
    agent_message_factory: AgentMessageFactory,
) -> AgentMessage:
    return agent_message_factory()
