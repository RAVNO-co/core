import asyncio

import pytest

from core.adapters.database.receipt_gateway import ReceiptDBGateway
from core.application.common.database import ReceiptNotFoundError
from core.domain.models import RealUser
from tests.adapters.database.mocks import (
    SavedReceiptFactory,
    SavedUserFactory,
)
from tests.mocks import ReceiptFactory


async def test_receipt_insertion(
    receipt_factory: ReceiptFactory,
    receipt_gateway: ReceiptDBGateway,
    saved_user_factory: SavedUserFactory,
) -> None:
    local_receipt = receipt_factory()
    for user_id in local_receipt.participant_ids:
        await saved_user_factory(id=user_id)

    await receipt_gateway.upsert(local_receipt)

    saved_receipt = await receipt_gateway.select(id=local_receipt.id)
    assert saved_receipt == local_receipt


async def test_receipt_updating(
    saved_receipt_factory: SavedReceiptFactory,
    receipt_factory: ReceiptFactory,
    receipt_gateway: ReceiptDBGateway,
    saved_user_factory: SavedUserFactory,
) -> None:
    existing_receipt = await saved_receipt_factory()
    updated_receipt = receipt_factory(
        id=existing_receipt.id, created_at=existing_receipt.created_at
    )
    for user_id in updated_receipt.participant_ids:
        await saved_user_factory(id=user_id)

    await receipt_gateway.upsert(updated_receipt)

    saved_receipt = await receipt_gateway.select(id=updated_receipt.id)
    assert saved_receipt == updated_receipt


async def test_receipt_selection_by_id(
    saved_receipt_factory: SavedReceiptFactory,
    receipt_gateway: ReceiptDBGateway,
) -> None:
    existing_receipt = await saved_receipt_factory()

    selected_receipt = await receipt_gateway.select(id=existing_receipt.id)

    assert selected_receipt == existing_receipt


async def test_non_existent_receipt_selection(
    receipt_factory: ReceiptFactory,
    receipt_gateway: ReceiptDBGateway,
) -> None:
    non_existent_receipt = receipt_factory()

    with pytest.raises(ReceiptNotFoundError):
        await receipt_gateway.select(id=non_existent_receipt.id)


MULTIPLE_RECEIPTS_LIMIT = 3


async def test_multiple_receipts_selection_by_participant_ids(
    real_user: RealUser,
    saved_receipt_factory: SavedReceiptFactory,
    receipt_gateway: ReceiptDBGateway,
) -> None:
    existing_receipts = {
        receipt.id: receipt
        for receipt in [
            await saved_receipt_factory(author_id=real_user.id)
            for _ in range(MULTIPLE_RECEIPTS_LIMIT)
        ]
    }

    selected_receipts = await receipt_gateway.select_many(
        MULTIPLE_RECEIPTS_LIMIT, participant_ids=(real_user.id,)
    )

    assert len(selected_receipts) == len(existing_receipts)
    for receipt in selected_receipts:
        assert existing_receipts[receipt.id] == receipt


async def test_multiple_non_existend_receipts_selection(
    real_user: RealUser,
    receipt_gateway: ReceiptDBGateway,
) -> None:
    selected_receipts = await receipt_gateway.select_many(
        MULTIPLE_RECEIPTS_LIMIT, participant_ids=(real_user.id,)
    )

    assert not selected_receipts
