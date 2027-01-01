from collections import defaultdict
from decimal import Decimal
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openrouter import ChatOpenRouter
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

from core.application.common.agent import AgentI, HumanRequest
from core.application.common.ocr import ImageText
from core.domain.models import Receipt, User
from core.domain.value_objects import MessageText

from .templates import MOOD_TEMPLATES, system_prompt_template, env

llm = ChatOpenRouter(
    model="mistralai/ministral-3b-2512",
    temperature=0.7,
)


class MimicState(MessagesState):
    receipt: Receipt
    participants: list[User]
    discrepancies: list[Any]
    turn_count: int


def check_environment(receipt, participants, payments, consumptions):
    ids = {str(p.nickname): p.id for p in participants}
    names = {p.id: str(p.nickname) for p in participants}
    discrepancies = []

    for expected, actual, action in (
        (payments, FormPaymentTable()(receipt), "paid for"),
        (consumptions, FormConsumptionTable()(receipt), "consumed"),
    ):
        source, result = defaultdict(Decimal), defaultdict(Decimal)

        for nickname, settlement in expected.items():
            for i in settlement.items:
                source[ids[nickname], str(i.name), i.price.as_decimal()] += i.amount.as_decimal()

        for user_id, settlement in actual.items():
            if user_id is not None:
                for i in settlement.items:
                    result[user_id, str(i.name), i.price.as_decimal()] += i.amount.as_decimal()

        for user_id, name, price in source.keys() | result.keys():
            diff = source[user_id, name, price] - result[user_id, name, price]
            if diff:
                discrepancies.append(
                    f"{names[user_id]} {action} {abs(diff)} "
                    f"{'more' if diff > 0 else 'less'} units of {name} than the agent stated"
                )

    return discrepancies

def create_mimic(
    agent: AgentI,
    payments,
    consumptions,
    transcribed_photos: ImageText,
    mood: str,
    max_turns: int = 10,
):

    def format_prompt(state: MimicState) -> str:
        def format_participants(participants) -> str:
            return "\n".join(f"- {p.nickname}" for p in participants)

        def format_settlements(table) -> str:
            result = []

            for user, settlement in table.items():
                result.append(f"{user}:")

                for item in settlement.items:
                    result.append(
                        f"  - {item.name}: amount {item.amount.as_decimal()}"
                    )

            return "\n".join(result)

        def format_receipt(payments) -> str:
            items = {}

            for settlement in payments.values():
                for item in settlement.items:
                    items[item.name, item.price] = item.price

            return "\n".join(
                f"- {name}: {price.as_decimal()} dollars/item"
                for name, price in items
            )

        def format_discrepancies(discrepancies) -> str:
            if not discrepancies:
                return ""
            return "\n".join(discrepancies)

        def format_mood(mood: str) -> str:
            mood_template_name = MOOD_TEMPLATES[mood]
            mood_template = env.get_template(mood_template_name)
            return mood_template.render()
        
        
        participants = state["participants"]
        discrepancies = state["discrepancies"]
        context = {
            "mood": format_mood(mood),
            "participants": format_participants(participants),
            "payments": format_settlements(payments),
            "consumptions": format_settlements(consumptions),
            "receipt": format_receipt(payments),
            "discrepancies": format_discrepancies(discrepancies),
        }

        return system_prompt_template.render(**context)

    async def generate_message(state: MimicState):
        response = await llm.ainvoke(
            [
                SystemMessage(content=format_prompt(state)),
                *state["messages"],
            ]
        )

        return {"messages": [AIMessage(content=response.content)]}

    async def call_agent(state: MimicState):
        response = await agent.invoke(
            HumanRequest(
                user_id=state["receipt"].author_id,
                message_text=MessageText(str(state["messages"][-1].content)),
                transcribed_audios=(),
                transcribed_photos=transcribed_photos
                if state["turn_count"] == 0
                else (),
                receipt=state["receipt"],
                participants=state["participants"],
            )
        )

        return {
            "messages": [HumanMessage(content=str(response.answer))],
            "receipt": response.updated_receipt,
            "participants": response.updated_participants,
            "turn_count": state["turn_count"] + 1,
        }

    def check(state: MimicState):
        return {
            "discrepancies": check_environment(
                state["receipt"],
                state["participants"],
                payments,
                consumptions,
            )
        }

    def route(state: MimicState):
        return (
            "continue"
            if state["discrepancies"] and state["turn_count"] < max_turns
            else "stop"
        )

    graph = StateGraph(MimicState)

    graph.add_node("generate_message", generate_message)
    graph.add_node("call_agent", call_agent)
    graph.add_node("check", check)

    graph.add_edge(START, "generate_message")
    graph.add_edge("generate_message", "call_agent")
    graph.add_edge("call_agent", "check")

    graph.add_conditional_edges(
        "check",
        route,
        {"continue": "generate_message", "stop": END},
    )

    return graph.compile(checkpointer=InMemorySaver())
