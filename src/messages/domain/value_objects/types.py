from enum import StrEnum
from typing import NewType
from uuid import UUID

MessageID = NewType("MessageID", UUID)

MessageText = NewType("MessageText", str)

FilePath = NewType("FilePath", str)


class AttachmentType(StrEnum):
    Photo = "photo"
    Audio = "audio"
