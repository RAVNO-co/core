from dataclasses import dataclass
from typing import final

from core.application.common import Interactor
from core.application.common.database import (
    ExternalIDDBGatewayI,
    TransactionManagerI,
    UserDBGatewayI,
)
from core.application.common.external_id_provider import ExternalIDProviderI
from core.domain.services import CreateRealUser
from core.domain.value_objects import (
    UserID,
    UserNickname,
)


@dataclass(frozen=True, slots=True)
class RegisterUserDTO:
    nickname: UserNickname


@dataclass(frozen=True, slots=True)
class RegisterUserResultDTO:
    user_id: UserID


@final
@dataclass(frozen=True, slots=True)
class RegisterUser(Interactor[RegisterUserDTO, RegisterUserResultDTO]):
    create_user_service: CreateRealUser
    transaction_manager: TransactionManagerI
    user_db_gateway: UserDBGatewayI
    external_id_db_gateway: ExternalIDDBGatewayI
    external_id_provider: ExternalIDProviderI

    async def __call__(
        self, context: RegisterUserDTO
    ) -> RegisterUserResultDTO:
        user = self.create_user_service(context.nickname)
        external_id = self.external_id_provider.get_current_user_external_id()

        async with self.transaction_manager:
            await self.user_db_gateway.upsert(user)
            await self.external_id_db_gateway.insert(
                user.id,
                external_id,
            )

        return RegisterUserResultDTO(user_id=user.id)
