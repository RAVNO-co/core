from typing import Any, Protocol, TypedDict, Unpack

import pytest
from mimesis import Field, Schema
from mimesis.types import CallableSchema

from messages.domain.models import FilePointer
from messages.domain.services import CreateFilePointer
from messages.domain.value_objects import Filename


class FilePointerData(TypedDict, total=False):
    s3_file_key: Filename


class FilePointerDataFactory(Protocol):
    def __call__(
        self, **fields: Unpack[FilePointerData]
    ) -> FilePointerData: ...


class FilePointerFactory(Protocol):
    def __call__(self, **fields: Unpack[FilePointerData]) -> FilePointer: ...


def file_pointer_schema_factory(field: Field) -> CallableSchema:

    def schema() -> dict[str, Any]:
        return {
            "s3_file_key": Filename(
                f"{field('uuid_object')}{field('file.extension')}"
            ),
        }

    return schema


@pytest.fixture
def file_pointer_data_factory(mimesis_field: Field) -> FilePointerDataFactory:
    def factory(**fields: Unpack[FilePointerData]) -> FilePointerData:
        schema = Schema(
            schema=file_pointer_schema_factory(mimesis_field),
            iterations=1,
        )
        return {**schema.create()[0], **fields}  # type:ignore[typeddict-item]

    return factory


@pytest.fixture
def file_pointer_data(
    file_pointer_data_factory: FilePointerDataFactory,
) -> FilePointerData:
    return file_pointer_data_factory()


create_file_pointer = CreateFilePointer()


@pytest.fixture
def file_pointer_factory(
    file_pointer_data_factory: FilePointerDataFactory,
) -> FilePointerFactory:
    def factory(**fields: Unpack[FilePointer]) -> FilePointer:
        data = file_pointer_data_factory(**fields)
        return create_file_pointer(data["s3_file_key"])

    return factory


@pytest.fixture
def file_pointer(
    file_pointer_factory: FilePointerFactory,
) -> FilePointer:
    return file_pointer_factory()
