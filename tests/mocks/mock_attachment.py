import random
from typing import Any, Protocol, TypedDict, Unpack

import pytest
from mimesis import Field, Schema
from mimesis.types import CallableSchema

from messages.domain.models import Attachment
from messages.domain.services import CreateAttachment
from messages.domain.value_objects import AttachmentType, FilePath


class AttachmentData(TypedDict, total=False):
    file_path: FilePath
    attachment_type: AttachmentType


class AttachmentDataFactory(Protocol):
    def __call__(self, **fields: Unpack[AttachmentData]) -> AttachmentData: ...


class AttachmentFactory(Protocol):
    def __call__(self, **fields: Unpack[AttachmentData]) -> Attachment: ...


def attachment_schema_factory(field: Field) -> CallableSchema:

    def schema() -> dict[str, Any]:
        return {
            "file_path": FilePath(
                f"{field('uuid_object')}{field('file.extension')}"
            ),
            "attachment_type": random.choice(["photo", "audio"]),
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
    def factory(**fields: Unpack[Attachment]) -> Attachment:
        data = attachment_data_factory(**fields)
        return create_attachment(data["file_path"], data["attachment_type"])

    return factory


@pytest.fixture
def attachment(
    attachment_factory: AttachmentFactory,
) -> Attachment:
    return attachment_factory()
