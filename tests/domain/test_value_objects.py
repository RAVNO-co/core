from copy import copy, deepcopy
from decimal import Decimal
from random import randint, uniform

import pytest

from core.domain.exceptions import ImpossibleAmountError
from core.domain.value_objects import Amount, Money

ValueObject = type[Amount]


def random_decimal(minimum: float = 1, maximum: float = 100) -> Decimal:
    return Decimal(str(uniform(minimum, maximum)))


@pytest.mark.parametrize(
    "value",
    [0, -1, Decimal(0), Decimal(-1), "Infinity", "-Infinity", "NaN"],
)
@pytest.mark.parametrize("value_object", [Amount, Money])
def test_amounts_reject_invalid_values(
    value: int | Decimal | str, value_object: ValueObject
) -> None:
    with pytest.raises(ImpossibleAmountError) as exc_info:
        value_object(value)

    assert exc_info.value.value is None
    assert isinstance(exc_info.value.tried, Decimal)
    if value == "NaN":
        assert exc_info.value.tried.is_nan()
    else:
        assert exc_info.value.tried == Decimal(value)


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_constructing_from_an_amount_copies_its_value(
    value_object: ValueObject,
) -> None:
    original_value = random_decimal()
    original = value_object(original_value)

    result = value_object(original)

    assert result.as_decimal() == original_value
    assert result is not original


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_addition_returns_a_new_value_object(
    value_object: ValueObject,
) -> None:
    value = random_decimal(10, 100)
    added = random_decimal(1, 9)
    amount = value_object(value)

    result = amount + value_object(added)

    assert type(result) is value_object
    assert result.as_decimal() == value + added
    assert amount.as_decimal() == value


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_addition_accepts_integers_and_zero_is_an_identity(
    value_object: ValueObject,
) -> None:
    value = random_decimal(10, 100)
    amount = value_object(value)

    assert (amount + 2).as_decimal() == value + 2
    assert amount + 0 is amount


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_addition_accepts_negative_integers(
    value_object: ValueObject,
) -> None:
    value = random_decimal(10, 100)
    added = randint(-10, -1)
    amount = value_object(value)

    assert (amount + added).as_decimal() == value + added


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_reverse_addition(value_object: ValueObject) -> None:
    value = random_decimal(10, 100)
    amount = value_object(value)
    added = random_decimal(1, 9)

    assert (2 + amount).as_decimal() == value + 2
    assert (value_object(added) + amount).as_decimal() == added + value


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_subtraction_returns_a_new_value_object(
    value_object: ValueObject,
) -> None:
    value = random_decimal(10, 100)
    subtracted = random_decimal(1, 9)
    amount = value_object(value)

    result = amount - value_object(subtracted)

    assert type(result) is value_object
    assert result.as_decimal() == value - subtracted
    assert amount.as_decimal() == value


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_subtraction_accepts_integers_and_zero_is_an_identity(
    value_object: ValueObject,
) -> None:
    value = random_decimal(10, 100)
    amount = value_object(value)

    assert (amount - 2).as_decimal() == value - 2
    assert amount - 0 is amount


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_subtraction_accepts_negative_integers(
    value_object: ValueObject,
) -> None:
    value = random_decimal(10, 100)
    subtracted = randint(-10, -1)
    amount = value_object(value)

    assert (amount - subtracted).as_decimal() == value - subtracted


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_in_place_arithmetic_is_immutable(value_object: ValueObject) -> None:
    value = random_decimal(10, 100)
    amount = value_object(value)

    added = amount
    added += 2
    subtracted = amount
    subtracted -= 2

    assert added.as_decimal() == value + 2
    assert subtracted.as_decimal() == value - 2
    assert amount.as_decimal() == value
    assert added is not amount
    assert subtracted is not amount


def test_subtraction_rejects_a_non_positive_result() -> None:
    value = Amount("2")

    with pytest.raises(ImpossibleAmountError) as exc_info:
        value - 2

    assert exc_info.value.value == Decimal(2)
    assert exc_info.value.tried == Decimal(0)


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_comparisons_with_another_value_object(
    value_object: ValueObject,
) -> None:
    smaller = value_object("2")
    larger = value_object("3")

    assert smaller != larger
    assert smaller < larger
    assert smaller <= larger
    assert larger > smaller
    assert larger >= smaller
    assert smaller <= value_object("2")
    assert larger >= value_object("3")


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_comparisons_with_integers(value_object: ValueObject) -> None:
    value = value_object("2")

    assert value != 0
    assert value == 2  # ruff: ignore[magic-value-comparison]
    assert value < 3  # ruff: ignore[magic-value-comparison]
    assert value <= 2  # ruff: ignore[magic-value-comparison]
    assert value > 1
    assert value >= 2  # ruff: ignore[magic-value-comparison]
    assert value > 0
    assert value > -1
    assert value >= 0
    assert value >= -1
    assert not value < 0
    assert not value <= -1
    assert not value <= 0


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_multiplication_preserves_the_expected_value_object(
    value_object: ValueObject,
) -> None:
    value = random_decimal(1, 100)
    multiplier = random_decimal(1, 10)
    amount = value_object(value)

    result = amount * value_object(multiplier)

    assert type(result) is value_object
    assert result.as_decimal() == value * multiplier


def test_amount_times_money_returns_money() -> None:
    result = Amount("2.50") * Money("4")

    assert type(result) is Money
    assert result.as_decimal() == Decimal("10.00")


def test_money_times_amount_returns_money() -> None:
    result = Money("4") * Amount("2.50")

    assert type(result) is Money
    assert result.as_decimal() == Decimal("10.00")


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_rounding_returns_a_new_value_object(
    value_object: ValueObject,
) -> None:
    value = random_decimal(1, 100)
    amount = value_object(value)

    result = round(amount, 2)

    assert type(result) is value_object
    assert result.as_decimal() == round(value, 2)
    assert result is not amount


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_copying_returns_the_same_immutable_object(
    value_object: ValueObject,
) -> None:
    value = value_object(random_decimal())

    assert copy(value) is value
    assert deepcopy(value) is value


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_as_decimal_returns_the_underlying_decimal(
    value_object: ValueObject,
) -> None:
    decimal = random_decimal()
    value = value_object(decimal)

    result = value.as_decimal()

    assert result == decimal
    assert isinstance(result, Decimal)


@pytest.mark.parametrize("value_object", [Amount, Money])
def test_hash(
    value_object: ValueObject,
) -> None:
    value = value_object(random_decimal())

    hash(value)
