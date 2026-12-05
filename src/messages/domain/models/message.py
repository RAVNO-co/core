from dataclasses import dataclass

from messages.domain.value_objects import (
    UserID,
    MessageID,
    ReceiptID,
    MessageText,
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
