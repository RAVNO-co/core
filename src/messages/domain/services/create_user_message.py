from uuid import uuid7

from core.domain.models.user import RealUser
from core.domain.value_objects import ReceiptID
from messages.domain.models import Attachment, UserMessage
from messages.domain.value_objects import MessageID, MessageText


class CreateUserMessage:
    def __call__(
        self,
        text: MessageText,
        attachments: list[Attachment],
        author: RealUser,
        receipt_id: ReceiptID,
    ) -> UserMessage:
        return UserMessage(
            id=MessageID(uuid7()),
            text=text,
            attachments=attachments,
            author_id=author.id,
            receipt_id=receipt_id,
        )
