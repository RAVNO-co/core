from dataclasses import dataclass
from typing import Annotated

from typing_extensions import Doc

from messages.domain.value_objects import (
    ReceiptID,
    ReceiptTitle,
    UserID,
)


@dataclass
class Receipt:
    id: ReceiptID
    title: ReceiptTitle
    author_id: UserID

    participant_ids: Annotated[set[UserID], Doc("author_id included")]

