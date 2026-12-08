from uuid import uuid7

from core.domain.value_objects import ReceiptID, UserID
from messages.domain.models import FilePointer, Message
from messages.domain.value_objects import MessageID, MessageText


class CreateMessage:
    def __call__(
        self,
        text: MessageText,
        images: list[FilePointer],
        audios: list[FilePointer],
        author_id: UserID,
        receipt_id: ReceiptID,
    ) -> Message:
        return Message(
            id=MessageID(uuid7()),
            text=text,
            images=images,
            audios=audios,
            author_id=author_id,
            receipt_id=receipt_id,
        )
