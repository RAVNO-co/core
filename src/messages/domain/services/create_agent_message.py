from uuid import uuid7

from core.domain.value_objects import ReceiptID
from messages.domain.models import AgentMessage
from messages.domain.value_objects import MessageID, MessageText


class CreateAgentMessage:
    def __call__(
        self,
        text: MessageText,
        receipt_id: ReceiptID,
    ) -> AgentMessage:
        return AgentMessage(
            id=MessageID(uuid7()),
            text=text,
            receipt_id=receipt_id,
            # receipt_diff
        )
