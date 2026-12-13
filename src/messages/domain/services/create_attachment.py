from typing import Literal

from messages.domain.models import Attachment
from messages.domain.value_objects import FilePath


class CreateAttachment:
    def __call__(
        self, file_path: FilePath, attachment_type: Literal["audio", "photo"]
    ) -> Attachment:
        return Attachment(file_path=file_path, attachment_type=attachment_type)
