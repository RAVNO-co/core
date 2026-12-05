from typing import BinaryIO, NewType
from uuid import UUID

UserID = NewType("UserID", UUID)
MessageID = NewType("MessageID", UUID)
ReceiptID = NewType("ReceiptID", UUID)

ReceiptTitle = NewType("ReceiptTitle", str)

UserNickname = NewType("UserNickname", str)

MessageText = NewType("MessageText", str)

Filename = NewType("Filename", str)
