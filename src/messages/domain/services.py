import mimetypes
from pathlib import Path
from uuid import uuid7

from core.domain.models.user import RealUser
from core.domain.value_objects import (
    ReceiptID,
)
from messages.domain.exceptions import (
    UnknownContentTypeError,
    UnsupportedContentTypeError,
)
from messages.domain.models import AgentMessage, UserMessage
from messages.domain.value_objects import (
    Attachment,
    AttachmentType,
    FilePath,
    MessageID,
    MessageText,
)


class CreateAttachment:
    def __call__(self, source_file_path: FilePath) -> Attachment:
        suffix = Path(source_file_path).suffix
        attachment_file_path = uuid7().hex + suffix
        content_type, _ = mimetypes.guess_file_type(attachment_file_path)
        if content_type is None:
            raise UnknownContentTypeError(file_path=source_file_path)
        attachment_type: AttachmentType | None = None
        match content_type.split("/")[0]:
            case "image":
                attachment_type = AttachmentType.Photo
            case "audio":
                attachment_type = AttachmentType.Audio
            case _:
                raise UnsupportedContentTypeError(file_path=source_file_path)

        return Attachment(
            file_path=FilePath(attachment_file_path),
            attachment_type=attachment_type,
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
            # TODO(@matv864): Add receipt diffs - https://github.com/RAVNO-co/core/issues/91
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
