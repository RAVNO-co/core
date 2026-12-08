from typing import NewType
from uuid import UUID

MessageID = NewType("MessageID", UUID)

MessageText = NewType("MessageText", str)

Filename = NewType("Filename", str)
