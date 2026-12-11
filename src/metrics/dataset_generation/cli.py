from unittest.mock import Mock

import click

from metrics.dataset_generation.generator import TestGenerator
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
    "-n", "--number_of_tests", help="number of tests created", type=int
)
@click.option(
    "--name", "dataset_name", help="name of dataset to be created", type=str
)
def generate_dataset_cmd(number_of_tests: int, dataset_name: str) -> None:
    generator = TestGenerator(
        variant_target_meals=VARIANT_TARGET_MEALS,
        variant_target_names=VARIANT_TARGET_NAMES,
        prompt_template=PROMPT_TEMPLATE,
    )
    dataset = langfuse_sdk.create_dataset(dataset_name)

    for _ in range(number_of_tests):
        input_dto = generator.generate_test_input()
        for mood in MOODS:
            test_input = {
                "users": input_dto.users,
                "payments": input_dto.payments,
                "consumptions": input_dto.consumptions,
                "mood": mood,
            }
            test_output = {}
            test_meta = {}

            dataset.add_test(test_input, test_output, test_meta)
