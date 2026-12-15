from collections.abc import Iterable, Sequence
from typing import Protocol, TypedDict, Unpack

from core.domain.models import User
from core.domain.value_objects import UserID


class UserFilters(TypedDict, total=False):
    id: UserID


class MultipleUsersFilters(TypedDict, total=False):
    ids: Sequence[UserID]


class UserDBGatewayI(Protocol):
    async def select(self, **filters: Unpack[UserFilters]) -> User:
        """Find user that satisfies all **filters
        Raises:
            UserNotFoundError: user was not found
        """
        ...

    async def select_many(
        self, **filters: Unpack[MultipleUsersFilters]
    ) -> tuple[User, ...]: ...

    async def upsert(self, user: User) -> None:
        """Persist a user
        updating an existing record when applicable
        """
        ...

    async def bulk_upsert(self, users: Iterable[User]) -> None:
        """Persist multiple users
        updating an existing records when applicable
        """
        ...


class UserNotFoundError(Exception): ...
