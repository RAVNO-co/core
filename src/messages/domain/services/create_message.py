from datetime import UTC, datetime
from uuid import uuid7

from messages.domain.models import RealUser, Message
from messages.domain.value_objects import MessageID, MessageText, ReceiptID, FilePointer


class CreateMessage:
    def __call__(
            self,
            author: RealUser,
            text: MessageText,
            receipt_id: ReceiptID,
            images: list[FilePointer],
            audios: list[FilePointer],
        ) -> Message:
        return Message(
            id=MessageID(uuid7()),
            images=images,
            audios=audios,
            text=text,
            author_id=author.id,
            receipt_id=receipt_id
        )
