from typing import Any, Protocol, TypedDict, Unpack, cast

import pytest
from mimesis import Field, Schema
from mimesis.types import CallableSchema

from core.domain.models import RealUser
from core.domain.value_objects import ReceiptID, UserID
from messages.domain.models import Attachment, UserMessage
from messages.domain.services import CreateUserMessage
from messages.domain.value_objects import MessageID, MessageText

from .mock_attachment import AttachmentData, attachment_schema_factory
from .mock_user import RealUserFactory


class UserMessageData(TypedDict, total=False):
    id: MessageID
    text: MessageText
    attachments: list[Attachment]
    author: RealUser
    receipt_id: ReceiptID


class UserMessageDataFactory(Protocol):
    def __call__(
        self,
        min_attachment_collection_length: int = 0,
        **fields: Unpack[UserMessageData],
    ) -> UserMessageData: ...


class UserMessageFactory(Protocol):
    def __call__(
        self,
        min_attachment_collection_length: int = 0,
        **fields: Unpack[UserMessageData],
    ) -> UserMessage: ...


def user_message_schema_factory(
    field: Field, min_attachment_collection_length: int
) -> CallableSchema:
    attachment_schema = attachment_schema_factory(field)

    def bulk_attachment_schema() -> tuple[AttachmentData, ...]:
        return tuple(
            item
            for item in (
                cast(AttachmentData, attachment_schema())
                for _ in range(
                    field(
                        "integer_number",
                        start=min_attachment_collection_length,
                        end=10,
                    )
                )
            )
        )

    def schema() -> dict[str, Any]:
        attachments = bulk_attachment_schema()
        return {
            "id": MessageID(field("uuid_object")),
            "text": MessageText(field("text", quantity=1)),
            "attachments": attachments,
            "author_id": UserID(field("uuid_object")),
            "receipt_id": ReceiptID(field("uuid_object")),
        }

    return schema


@pytest.fixture
def user_message_data_factory(mimesis_field: Field) -> UserMessageDataFactory:
    def factory(**fields: Unpack[UserMessageData]) -> UserMessageData:
        schema = Schema(
            schema=user_message_schema_factory(
                mimesis_field, min_attachment_collection_length=0
            ),
            iterations=1,
        )
        return {**schema.create()[0], **fields}  # type:ignore[typeddict-item]

    return factory


@pytest.fixture
def user_message_data(
    user_message_data_factory: UserMessageDataFactory,
) -> UserMessageData:
    return user_message_data_factory()


create_user_message = CreateUserMessage()


def map_mock_user_message(data: UserMessageData) -> UserMessage:
    return create_user_message(
        text=data["text"],
        attachments=data["attachments"],
        author=data["author"],
        receipt_id=data["receipt_id"],
    )


@pytest.fixture
def user_message_factory(
    user_message_data_factory: UserMessageDataFactory,
    real_user_factory: RealUserFactory,
) -> UserMessageFactory:
    def factory(**fields: Unpack[UserMessageData]) -> UserMessageData:
        data = user_message_data_factory(**fields)
        data["author"] = real_user_factory(id=data["author_id"])
        return map_mock_user_message(data)

    return factory


@pytest.fixture
def user_message(
    user_message_factory: UserMessageFactory,
) -> UserMessage:
    return user_message_factory()
