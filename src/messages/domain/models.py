from dataclasses import dataclass

from core.domain.value_objects import ReceiptID, UserID
from messages.domain.value_objects import (
    Attachment,
    MessageID,
    MessageText,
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
    # TODO(@matv864): Add receipt diffs - https://github.com/RAVNO-co/core/issues/91
