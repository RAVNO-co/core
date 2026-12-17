import mimetypes
from pathlib import Path
from typing import Literal
from uuid import uuid7

from messages.domain.exceptions import (
    UnknownContentTypeError,
    UnsupportedContentTypeError,
)
from messages.domain.models import Attachment
from messages.domain.value_objects import FilePath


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
