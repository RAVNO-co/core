from typing import Any, Protocol, TypedDict, Unpack

import pytest
from mimesis import Field, Schema
from mimesis.enums import FileType
from mimesis.types import CallableSchema

from messages.domain.services import CreateAttachment
from messages.domain.value_objects import Attachment, AttachmentType, FilePath


class AttachmentData(TypedDict, total=False):
    file_path: FilePath
    attachment_type: AttachmentType


class AttachmentDataFactory(Protocol):
    def __call__(self, **fields: Unpack[AttachmentData]) -> AttachmentData: ...


class AttachmentFactory(Protocol):
    def __call__(self, **fields: Unpack[AttachmentData]) -> Attachment: ...


def attachment_schema_factory(field: Field) -> CallableSchema:

    def schema() -> dict[str, Any]:
        file_type, attachment_type = field(
            "choice",
            items=[
                (FileType.IMAGE, AttachmentType.PHOTO),
                (FileType.AUDIO, AttachmentType.AUDIO),
            ],
        )
        return {
            "file_path": FilePath(field("file_name", file_type=file_type)),
            "attachment_type": attachment_type,
        }

    return schema


@pytest.fixture
def attachment_data_factory(mimesis_field: Field) -> AttachmentDataFactory:
    def factory(**fields: Unpack[AttachmentData]) -> AttachmentData:
        schema = Schema(
            schema=attachment_schema_factory(mimesis_field),
            iterations=1,
        )
        return {**schema.create()[0], **fields}  # type:ignore[typeddict-item]

    return factory


@pytest.fixture
def attachment_data(
    attachment_data_factory: AttachmentDataFactory,
) -> AttachmentData:
    return attachment_data_factory()


create_attachment = CreateAttachment()


@pytest.fixture
def attachment_factory(
    attachment_data_factory: AttachmentDataFactory,
) -> AttachmentFactory:
    def factory(**fields: Unpack[AttachmentData]) -> Attachment:
        data = attachment_data_factory(**fields)
        return Attachment(
            file_path=data["file_path"],
            attachment_type=data["attachment_type"],
        )

    return factory


@pytest.fixture
def attachment(
    attachment_factory: AttachmentFactory,
) -> Attachment:
    return attachment_factory()
