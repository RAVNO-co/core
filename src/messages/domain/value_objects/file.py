from dataclasses import dataclass

from .types import Filename


@dataclass(frozen=True, slots=True)
class FilePointer:
    s3_file_key: Filename
