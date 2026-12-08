from dataclasses import dataclass

from messages.domain.value_objects import Filename


@dataclass(frozen=True, slots=True)
class FilePointer:
    s3_file_key: Filename
