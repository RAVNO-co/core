from pathlib import Path
from typing import Literal
from uuid import UUID

import pytest
from mimesis import File, Text
from mimesis.enums import FileType

from core.domain.exceptions import (
    AccessDeniedError,
    ReceiptNotFullyFilledError,
)
from core.domain.models import Receipt
from core.domain.services import (
    CreateDummyUser,
    CreateLineItem,
    CreateRealUser,
    CreateReceipt,
    EnsureAccess,
    FormConsumptionTable,
    FormPaymentTable,
    FormTransactionInstructions,
)
from messages.domain.exceptions import (
    UnknownContentTypeError,
    UnsupportedContentTypeError,
)
from messages.domain.services import (
    CreateAgentMessage,
    CreateAttachment,
    CreateUserMessage,
)
from messages.domain.value_objects import AttachmentType, FilePath
from tests.domain.asserts import assert_matched_settlements_and_assignes
from tests.domain.setups import fulfill_receipt
from tests.mocks import (
    AgentMessageData,
    AttachmentData,
    LineItemData,
    RealUserFactory,
    ReceiptData,
    ReceiptFactory,
    UserData,
    UserMessageData,
)


def test_dummy_user_cretion(
    create_dummy_user: CreateDummyUser, user_data: UserData
) -> None:
    dummy = create_dummy_user(user_data["nickname"])

    assert dummy.nickname == user_data["nickname"]


def test_real_user_creation(
    create_real_user: CreateRealUser, user_data: UserData
) -> None:
    real = create_real_user(user_data["nickname"])

    assert real.nickname == user_data["nickname"]


def test_create_line_item_service(
    create_line_item: CreateLineItem, line_item_data: LineItemData
) -> None:
    line_item = create_line_item(
        line_item_data["name"],
        line_item_data["total_amount"],
        line_item_data["price"],
    )

    assert line_item.name == line_item_data["name"]
    assert line_item.total_amount == line_item_data["total_amount"]
    assert line_item.price == line_item_data["price"]
    assert not line_item.payments
    assert not line_item.consumptions


def test_receipt_creation(
    create_receipt: CreateReceipt,
    real_user_factory: RealUserFactory,
    receipt_data: ReceiptData,
) -> None:
    author = real_user_factory(id=receipt_data["author_id"])

    receipt = create_receipt(author, receipt_data["title"])

    assert receipt.author_id == author.id
    assert len(receipt.participant_ids) == 1
    assert receipt.participant_ids.pop() == author.id
    assert not receipt.items


def test_attachment_creation(
    create_attachment: CreateAttachment,
    attachment_data: AttachmentData,
) -> None:
    attachment = create_attachment(attachment_data["file_path"])

    assert (
        Path(attachment.file_path).suffix
        == Path(attachment_data["file_path"]).suffix
    )
    assert attachment.file_path.count(".") == 1
    assert UUID(hex=attachment.file_path.split(".")[0])


def test_attachment_various_mimetypes(
    create_attachment: CreateAttachment,
) -> None:
    def test_unsupported_content() -> None:
        create_attachment(
            source_file_path=FilePath(
                File().file_name(file_type=FileType.TEXT)
            )
        )

    def test_unknown_content() -> None:
        create_attachment(
            source_file_path=FilePath(f"{Text().color()}.{Text().color()}")
        )

    with pytest.raises(UnsupportedContentTypeError):
        test_unsupported_content()
    with pytest.raises(UnknownContentTypeError):
        test_unknown_content()


@pytest.mark.parametrize(
    ("file_path", "attachment_type"),
    [
        pytest.param(
            FilePath(File().file_name(file_type=FileType.IMAGE)),
            AttachmentType.Photo,
            id="photo",
        ),
        pytest.param(
            FilePath(File().file_name(file_type=FileType.AUDIO)),
            AttachmentType.Audio,
            id="audio",
        ),
    ],
)
def test_attachment_detection_type(
    create_attachment: CreateAttachment,
    file_path: FilePath,
    attachment_type: AttachmentType,
) -> None:
    attachment = create_attachment(file_path)

    assert attachment.attachment_type == attachment_type


def test_agent_message_creation(
    create_agent_message: CreateAgentMessage,
    agent_message_data: AgentMessageData,
) -> None:
    agent_message = create_agent_message(
        text=agent_message_data["text"],
        receipt_id=agent_message_data["receipt_id"],
    )
    assert agent_message.text == agent_message_data["text"]
    assert agent_message.receipt_id == agent_message_data["receipt_id"]


def test_user_message_creation(
    create_user_message: CreateUserMessage,
    real_user_factory: RealUserFactory,
    user_message_data: UserMessageData,
) -> None:
    author = real_user_factory(id=user_message_data["author_id"])  # type:ignore[typeddict-item]

    user_message = create_user_message(
        text=user_message_data["text"],
        attachments=user_message_data["attachments"],
        author=author,
        receipt_id=user_message_data["receipt_id"],
    )
    assert user_message.text == user_message_data["text"]
    assert user_message.attachments == user_message_data["attachments"]
    assert user_message.author_id == author.id
    assert user_message.receipt_id == user_message_data["receipt_id"]


@pytest.mark.parametrize(
    ("table_factory", "assignments"),
    [
        pytest.param(
            "form_consumption_table", "consumptions", id="consumption"
        ),
        pytest.param("form_payment_table", "payments", id="payment"),
    ],
)
def test_assignment_table_forming(
    request: pytest.FixtureRequest,
    receipt: Receipt,
    table_factory: str,
    assignments: Literal["consumptions", "payments"],
) -> None:
    table = request.getfixturevalue(table_factory)(receipt)

    assert_matched_settlements_and_assignes(table, receipt, assignments)


def test_transaction_intructions_dont_make_debtors_overpay(
    form_consumption_table: FormConsumptionTable,
    form_transaction_instructions: FormTransactionInstructions,
    receipt: Receipt,
) -> None:
    receipt = fulfill_receipt(receipt)

    instructions = form_transaction_instructions(receipt)

    consumption_table = form_consumption_table(receipt)
    for user_id in instructions:
        assert (
            sum(instructions[user_id].values())
            == consumption_table[user_id].total
        )


def test_transaction_intructions_cover_all_payments(
    form_payment_table: FormPaymentTable,
    form_transaction_instructions: FormTransactionInstructions,
    receipt_factory: ReceiptFactory,
) -> None:
    receipt = fulfill_receipt(receipt_factory(min_collection_length=1))

    instructions = form_transaction_instructions(receipt)

    total_payments = sum(
        settlement.total for settlement in form_payment_table(receipt).values()
    )
    transactions_sum = sum(
        sum(transaction.values()) for transaction in instructions.values()
    )
    assert total_payments == transactions_sum


def test_transiction_intructioins_is_filled_check(
    form_transaction_instructions: FormTransactionInstructions,
    receipt_factory: ReceiptFactory,
) -> None:
    with pytest.raises(ReceiptNotFullyFilledError):
        _ = form_transaction_instructions(
            receipt_factory(min_collection_length=5)
        )


def test_transaction_instructions_is_empty_on_empty_receipt(
    form_transaction_instructions: FormTransactionInstructions,
    receipt_factory: ReceiptFactory,
) -> None:
    res = form_transaction_instructions(receipt_factory(items=()))

    assert not res


def test_ensure_access_allows_participant_id(
    ensure_access: EnsureAccess, receipt: Receipt
) -> None:
    user_id = next(iter(receipt.participant_ids))

    ensure_access(receipt, user_id)


def test_ensure_access_denies_not_participant_id(
    ensure_access: EnsureAccess,
    receipt_factory: ReceiptFactory,
    user_data: UserData,
) -> None:
    receipt = receipt_factory(
        items=(), participant_ids=set()
    )  # Remove long participants list
    with pytest.raises(AccessDeniedError):
        ensure_access(receipt, user_data["id"])
