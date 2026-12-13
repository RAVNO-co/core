from dataclasses import dataclass

from messages.domain.value_objects import AttachmentType, FilePath


@dataclass
class Attachment:
    file_path: FilePath
    attachment_type: AttachmentType
