import contextlib
import random
from typing import Protocol, Unpack
from uuid import uuid4

import pytest

from core.adapters.database.external_id_gateway import ExternalIDDBGateway
from core.adapters.database.receipt_gateway import ReceiptDBGateway
from core.adapters.database.transaction_manager import TransactionManager
from core.adapters.database.user_gateway import UserDBGateway
from core.application.common.database import ExternalIDAlreadyExistsError
from core.domain.models import RealUser, Receipt
from core.domain.value_objects import (
    ExternalID,
    ExternalUserID,
    IntegrationProvider,
)
from tests.mocks import RealUserFactory, ReceiptData, ReceiptFactory, UserData


class SavedUserFactory(Protocol):
    """Creates saved to database real user"""

    async def __call__(
        self, **fields: Unpack[UserData]
    ) -> tuple[RealUser, ExternalID]: ...


class SavedReceiptFactory(Protocol):
    """Creates saved to database receipt"""

    async def __call__(
        self, min_collection_lenght: int = 0, **fields: Unpack[ReceiptData]
    ) -> Receipt: ...


@pytest.fixture(scope="session")
def saved_receipt_factory(
    receipt_factory: ReceiptFactory,
    receipt_gateway: ReceiptDBGateway,
    saved_user_factory: SavedUserFactory,
    transaction_manager: TransactionManager,
) -> SavedReceiptFactory:
    async def factory(
        min_collection_lenght: int = 0, **fields: Unpack[ReceiptData]
    ) -> Receipt:
        receipt = receipt_factory(min_collection_lenght, **fields)

        async with transaction_manager:
            for user_id in receipt.participant_ids:
                await saved_user_factory(id=user_id)
            await receipt_gateway.upsert(receipt)

        return receipt

    return factory


@pytest.fixture(scope="session")
def saved_user_factory(
    real_user_factory: RealUserFactory,
    user_gateway: UserDBGateway,
    external_id_gateway: ExternalIDDBGateway,
    transaction_manager: TransactionManager,
) -> SavedUserFactory:
    async def factory(
        **fields: Unpack[UserData],
    ) -> tuple[RealUser, ExternalID]:
        user = real_user_factory(**fields)
        external_id = ExternalID(
            id=ExternalUserID(uuid4()),
            provider=random.choice(tuple(IntegrationProvider)),
        )

        async with transaction_manager:
            await user_gateway.upsert(user)
            with contextlib.suppress(ExternalIDAlreadyExistsError):
                await external_id_gateway.insert(user.id, external_id)

        return user, external_id

    return factory
