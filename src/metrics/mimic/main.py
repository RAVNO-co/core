import uuid

from dotenv import load_dotenv
from langfuse import get_client
from decimal import Decimal
from core.domain.value_objects import Settlement, SettlementItem, Amount, LineItemID, LineItemName, Money
from core.application.common.ocr import ImageText
from core.application.common.agent import AgentI
from core.di import container
from core.domain.models import RealUser
from core.domain.services.create_receipt import CreateReceipt
from core.domain.value_objects import ReceiptTitle, UserID, UserNickname
from collections import defaultdict
from decimal import Decimal
load_dotenv()

from metrics.mimic.mimic import create_mimic

def parse_table(table, ids):
    return {
        nickname: Settlement([
            SettlementItem(
                line_item_id=ids.setdefault(
                    (i["name"], i["price"]["_value"]),
                    LineItemID(uuid.uuid4()),
                ),
                name=LineItemName(i["name"]),
                price=Money(Decimal(i["price"]["_value"])),
                amount=Amount(Decimal(i["amount"]["_value"])),
            )
            for i in settlement["items"]
        ])
        for nickname, settlement in table.items()
    }

def create_receipt_ocr(payments):
    items = defaultdict(Decimal)
    for settlement in payments.values():
        for item in settlement.items:
            items[item.name, item.price.as_decimal()] += item.amount.as_decimal()
    return ImageText("\n".join(f"{name}: {amount} × {price} руб." for (name, price), amount in items.items()))

async def main():
    langfuse = get_client()
    DATASET_NAME = "10-sample dataset"
    dataset = langfuse.get_dataset(DATASET_NAME)
    agent = await container.get(AgentI)

    for item in dataset.items:
        users = {
            nickname: uuid.uuid4()
            for nickname in item.input["users"]
        }

        users_iterator = iter(users.items())

        nickname, user_id = next(users_iterator)

        receipt = CreateReceipt()(
            author=RealUser(
                id=UserID(user_id),
                nickname=UserNickname(nickname),
            ),
            title=ReceiptTitle(str(uuid.uuid4())),
        )

        for _nickname, participant_id in users_iterator:
            receipt.append_participant(UserID(participant_id))

        ids = {}
        payments = parse_table(item.input["payments"], ids)
        consumptions = parse_table(item.input["consumptions"], ids)

        mimic = create_mimic(
            agent=agent,
            payments=payments,
            consumptions=consumptions,
            transcribed_photos=(create_receipt_ocr(payments),),
            mood=item.input["mood"],
        )

        result = await mimic.ainvoke(
            {
                "messages": [],
                "receipt": receipt,
                "participants": [
                    RealUser(
                        id=UserID(participant_id),
                        nickname=UserNickname(participant_nickname),
                    )
                    for participant_nickname, participant_id in users.items()
                ],
                "discrepancies": [],
                "turn_count": 0,
            },
            config={"configurable": {"thread_id": str(uuid.uuid4())}},
        )
        print(result)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())