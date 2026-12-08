import pytest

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
from messages.domain.services import (
    CreateMessage,
)


@pytest.fixture
def create_dummy_user() -> CreateDummyUser:
    return CreateDummyUser()


@pytest.fixture
def create_real_user() -> CreateRealUser:
    return CreateRealUser()


@pytest.fixture
def create_line_item() -> CreateLineItem:
    return CreateLineItem()


@pytest.fixture
def create_receipt() -> CreateReceipt:
    return CreateReceipt()


@pytest.fixture
def create_message() -> CreateMessage:
    return CreateMessage()


@pytest.fixture
def form_consumption_table() -> FormConsumptionTable:
    return FormConsumptionTable()


@pytest.fixture
def form_payment_table() -> FormPaymentTable:
    return FormPaymentTable()


@pytest.fixture
def form_transaction_instructions(
    form_payment_table: FormPaymentTable,
    form_consumption_table: FormConsumptionTable,
) -> FormTransactionInstructions:
    return FormTransactionInstructions(
        form_consumption_table, form_payment_table
    )


@pytest.fixture
def ensure_access() -> EnsureAccess:
    return EnsureAccess()
