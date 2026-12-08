from typing import Any, Protocol, TypedDict, Unpack, cast

import pytest
from mimesis import Field, Schema
from mimesis.types import CallableSchema

from core.domain.value_objects import ReceiptID, UserID
from messages.domain.models import FilePointer, Message
from messages.domain.services import CreateMessage
from messages.domain.value_objects import MessageID, MessageText

from .mock_file_pointer import FilePointerData, file_pointer_schema_factory


class MessageData(TypedDict, total=False):
    id: MessageID
    text: MessageText
    images: list[FilePointer]
    audios: list[FilePointer]
    author_id: UserID
    receipt_id: ReceiptID


class MessageDataFactory(Protocol):
    def __call__(
        self,
        min_file_collection_length: int = 0,
        **fields: Unpack[MessageData],
    ) -> MessageData: ...


class MessageFactory(Protocol):
    def __call__(
        self,
        min_file_collection_length: int = 0,
        **fields: Unpack[MessageData],
    ) -> Message: ...


def message_schema_factory(
    field: Field, min_file_collection_length: int
) -> CallableSchema:
    file_pointer_schema = file_pointer_schema_factory(field)

    def bulk_file_pointer_schema() -> tuple[FilePointerData, ...]:
        return tuple(
            item
            for item in (
                cast(FilePointerData, file_pointer_schema())
                for _ in range(
                    field(
                        "integer_number",
                        start=min_file_collection_length,
                        end=10,
                    )
                )
            )
        )

    def schema() -> dict[str, Any]:
        images = bulk_file_pointer_schema()
        audios = bulk_file_pointer_schema()

        return {
            "id": MessageID(field("uuid_object")),
            "text": MessageText(field("text", quantity=1)),
            "author_id": UserID(field("uuid_object")),
            "receipt_id": ReceiptID(field("uuid_object")),
            "images": images,
            "audios": audios,
        }

    return schema


@pytest.fixture
def message_data_factory(mimesis_field: Field) -> MessageDataFactory:
    def factory(**fields: Unpack[MessageData]) -> MessageData:
        schema = Schema(
            schema=message_schema_factory(
                mimesis_field, min_file_collection_length=0
            ),
            iterations=1,
        )
        return {**schema.create()[0], **fields}  # type:ignore[typeddict-item]

    return factory


@pytest.fixture
def message_data(
    message_data_factory: MessageDataFactory,
) -> MessageData:
    return message_data_factory()


create_message = CreateMessage()


def map_mock_message(data: MessageData) -> Message:
    return create_message(
        text=data["text"],
        images=data["images"],
        audios=data["audios"],
        author_id=data["author_id"],
        receipt_id=data["receipt_id"],
    )


@pytest.fixture
def message_factory(
    message_data_factory: MessageDataFactory,
) -> MessageFactory:
    def factory(**fields: Unpack[MessageData]) -> MessageData:
        data = message_data_factory(**fields)
        return map_mock_message(data)

    return factory


@pytest.fixture
def message(
    message_factory: MessageFactory,
) -> Message:
    return message_factory()
