from dataclasses import dataclass

from core.domain.value_objects import ReceiptID, UserID
from messages.domain.value_objects import (
    MessageID,
    MessageText,
)

from .attachment import (
    Attachment,
)


@dataclass
class UserMessage:
    id: MessageID
    text: MessageText
    attachments: list[Attachment]
    author_id: UserID
    receipt_id: ReceiptID


@dataclass
class AgentMessage:
    id: MessageID
    text: MessageText
    receipt_id: ReceiptID
    # receipt_diff
