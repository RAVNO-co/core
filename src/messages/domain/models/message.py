from dataclasses import dataclass

from core.domain.value_objects import ReceiptID, UserID
from messages.domain.value_objects import (
    MessageID,
    MessageText,
)

from .file_pointer import (
    FilePointer,
)


@dataclass
class Message:
    id: MessageID
    text: MessageText
    images: list[FilePointer]
    audios: list[FilePointer]
    author_id: UserID
    receipt_id: ReceiptID
