from dataclasses import dataclass
from enum import StrEnum
from typing import NewType
from uuid import UUID

MessageID = NewType("MessageID", UUID)

MessageText = NewType("MessageText", str)

FilePath = NewType("FilePath", str)


class AttachmentType(StrEnum):
    Photo = "photo"
    Audio = "audio"


@dataclass(slots=True, frozen=True)
class Attachment:
    file_path: FilePath
    attachment_type: AttachmentType
