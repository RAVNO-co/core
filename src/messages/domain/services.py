import mimetypes
from pathlib import Path
from typing import Literal
from uuid import uuid7

from core.domain.models.user import RealUser
from core.domain.value_objects import (
    ReceiptID,
)
from messages.domain.exceptions import (
    UnknownContentTypeError,
    UnsupportedContentTypeError,
)
from messages.domain.models import AgentMessage, Attachment, UserMessage
from messages.domain.value_objects import FilePath, MessageID, MessageText


class CreateAttachment:
    def __call__(self, file_path: FilePath) -> Attachment:
        suffix = Path(file_path).suffix
        new_file_path = uuid7().hex + suffix
        content_type, _ = mimetypes.guess_file_type(new_file_path)
        if content_type is None:
            raise UnknownContentTypeError(file_path=file_path)
        attachment_type: Literal["audio", "photo"] | None = None
        match content_type.split("/")[0]:
            case "image":
                attachment_type = "photo"
            case "audio":
                attachment_type = "audio"
            case _:
                raise UnsupportedContentTypeError(file_path=file_path)

        return Attachment(
            file_path=new_file_path, attachment_type=attachment_type
        )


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
