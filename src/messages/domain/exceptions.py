from core.domain.exceptions import DomainError
from messages.domain.value_objects import FilePath    


class UnknownContentTypeError(DomainError):
    file_path: FilePath

    def __init__(self, file_path: FilePath) -> None:
        self.file_path = file_path
        super().__init__()


class UnsupportedContentTypeError(DomainError):
    file_path: FilePath

    def __init__(self, file_path: FilePath) -> None:
        self.file_path = file_path
        super().__init__()
