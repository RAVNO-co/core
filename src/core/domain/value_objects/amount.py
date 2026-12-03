# mypy: disable-error-code="override"

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Self, SupportsIndex

from core.domain.exceptions import NegativeOrZeroAmountError

_NewAmount = Decimal | float | str
_DecimalCompatible = Decimal | int


# dataclass decoration is nedded for ormsgpack compatibility hack
@dataclass(init=False, eq=False, match_args=False)
class _NotNegativeImmutableValue:
    """Represents existing amount of smth

    Cant be less or equal 0
    """

    __slots__ = ("_value",)
    _value: Decimal

    def __new__(
        cls,
        value: _NewAmount | Self,
        /,
        prev: Decimal | None = None,
    ) -> Self:
        if isinstance(value, _NotNegativeImmutableValue):
            reduced_value = value.as_decimal()
        else:
            reduced_value = Decimal(value)

        if reduced_value <= 0 and reduced_value.is_finite():
            raise NegativeOrZeroAmountError(value=prev, tried=reduced_value)

        self = object.__new__(cls)
        self._value = reduced_value
        return self

    def __add__(self, value: _DecimalCompatible, /) -> Self:
        return self.__new__(self.__class__, self._value + value, self._value)

    def __mul__(self, value: _DecimalCompatible, /) -> Self:
        return self.__new__(self.__class__, self._value * value, self._value)

    def __sub__(self, value: _DecimalCompatible, /) -> Self:
        return self.__new__(self.__class__, self._value - value, self._value)

    def __iadd__(self, other: _DecimalCompatible, /) -> Self:
        return self.__add__(other)

    def __isub__(self, other: _DecimalCompatible, /) -> Self:
        return self.__sub__(other)

    def __radd__(self, other: Self | int) -> Self:
        if other == 0:
            return self

        if isinstance(other, int):
            value = Decimal(other)
        else:
            value = other.as_decimal()

        return self.__add__(value)

    def __eq__(self, value: Self | int, /) -> bool:
        if value == 0:
            return False
        if isinstance(value, int):
            value = self.__new__(self.__class__, value)

        return self._value == value.as_decimal()

    def __lt__(self, value: Self | int, /) -> bool:
        if value == 0:
            return False
        if isinstance(value, int):
            value = self.__new__(self.__class__, value)
        return self._value < value.as_decimal()

    def __le__(self, value: Self | int, /) -> bool:
        if value == 0:
            return False
        if isinstance(value, int):
            value = self.__new__(self.__class__, value)
        return self._value <= value.as_decimal()

    def __gt__(self, value: Self | int, /) -> bool:
        if value == 0:
            return True
        if isinstance(value, int):
            value = self.__new__(self.__class__, value)
        return self._value > value.as_decimal()

    def __ge__(self, value: Self | int, /) -> bool:
        if value == 0:
            return True
        if isinstance(value, int):
            value = self.__new__(self.__class__, value)
        return self._value >= value.as_decimal()

    def __hash__(self) -> int:
        return hash(self._value)

    def __round__(self, ndigits: SupportsIndex) -> Self:
        return self.__new__(self.__class__, round(self._value, ndigits))

    def __copy__(self) -> Self:
        return self

    def __deepcopy__(self, _memo: dict[int, Any]) -> Self:
        return self

    def as_decimal(self) -> Decimal:
        return self._value


class Amount(_NotNegativeImmutableValue):
    """Represents physical amount of smth both in quantitity and weight"""

    def __add__(self, value: Amount | int, /) -> Self:
        if value == 0:
            return self

        if isinstance(value, int):
            value = Amount(value)
        return super().__add__(value.as_decimal())

    # Price * Amount = total price
    def __mul__[T: Amount | Money](self, value: T, /) -> T:
        return type(value)(self._value * value.as_decimal())

    def __sub__(self, value: Amount | int, /) -> Self:
        if value == 0:
            return self

        if isinstance(value, int):
            value = Amount(value)
        return super().__sub__(value.as_decimal())

    def __iadd__(self, value: Amount | int, /) -> Self:
        return self.__add__(value)

    def __isub__(self, value: Amount | int, /) -> Self:
        return self.__sub__(value)


class Money(_NotNegativeImmutableValue):
    """Represents some amount of currency"""

    def __add__(self, value: Money | int, /) -> Self:
        if value == 0:
            return self

        if isinstance(value, int):
            value = Money(value)
        return super().__add__(value.as_decimal())

    def __mul__(self, value: Money | Amount, /) -> Money:
        return super().__mul__(value.as_decimal())

    def __sub__(self, value: Money | int, /) -> Self:
        if value == 0:
            return self

        if isinstance(value, int):
            value = Money(value)
        return super().__sub__(value.as_decimal())

    def __iadd__(self, value: Money | int, /) -> Self:
        if value == 0:
            return self

        if isinstance(value, int):
            value = Money(value)
        return super().__iadd__(value.as_decimal())

    def __isub__(self, value: Money | int, /) -> Self:
        if value == 0:
            return self

        if isinstance(value, int):
            value = Money(value)
        return super().__isub__(value.as_decimal())
