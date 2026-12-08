from messages.domain.models import FilePointer
from messages.domain.value_objects import Filename


class CreateFilePointer:
    def __call__(self, s3_file_key: Filename) -> FilePointer:
        return FilePointer(s3_file_key=s3_file_key)
