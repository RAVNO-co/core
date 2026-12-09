from unittest.mock import Mock

import click

from metrics.dataset_generation.generator import TestCreator
from metrics.dataset_generation.texts import (
    MOODS,
    PROMPT_TEMPLATE,
    VARIANT_TARGET_MEALS,
    VARIANT_TARGET_NAMES,
)

client = Mock()
langfuse_sdk = Mock()


@click.command()
@click.option(
    "-n", "number_of_tests", help="number of tests created", type=int
)
@click.option("--dataset-name", "dataset_name", type=str)
def generate_dataset_cmd(number_of_tests: int, dataset_name: str) -> None:
    generator = TestCreator(
        variant_target_meals=VARIANT_TARGET_MEALS,
        variant_target_names=VARIANT_TARGET_NAMES,
        prompt_template=PROMPT_TEMPLATE,
        client=client,
    )
    dataset = langfuse_sdk.create_dataset(dataset_name)

    for test_number in range(number_of_tests):
        items = generator.generate_test_item(test_number)
        users = items.participants
        payments = [
            payment
            for line_item in items.bill.lines
            for payment in line_item._payments
        ]
        consumptions = [
            consumption
            for line_item in items.bill.lines
            for consumption in line_item._consumptions
        ]

        for mood in MOODS:
            test_input = {
                "users": users,
                "payments": payments,
                "consumptions": consumptions,
                "mood": mood,
            }
            test_output = {}
            test_meta = {}

            dataset.add_test(test_input, test_output, test_meta)
