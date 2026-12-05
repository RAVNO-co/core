from uuid import uuid7

from messages.domain.models import RealUser, Receipt
from messages.domain.value_objects import ReceiptID, ReceiptTitle


class CreateReceipt:
    def __call__(self, author: RealUser, title: ReceiptTitle) -> Receipt:
        return Receipt(
            id=ReceiptID(uuid7()),
            title=title,
            author_id=author.id,
            participant_ids={author.id},
        )
