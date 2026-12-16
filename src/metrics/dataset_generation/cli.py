from datetime import UTC, datetime
from typing import Any

import click
import langfuse
from dotenv import load_dotenv

from metrics.dataset_generation.generator import TestGenerator
from metrics.dataset_generation.texts import (
    MOODS,
    VARIANT_MEALS,
    VARIANT_NAMES,
)


@click.command()
@click.option(
    "-n", "--number_of_tests", help="number of tests created", type=int
)
@click.option(
    "--name", "dataset_name", help="name of dataset to be created", type=str
)
def generate_dataset_cmd(number_of_tests: int, dataset_name: str) -> None:
    generator = TestGenerator(
        variant_meals=VARIANT_MEALS,
        variant_names=VARIANT_NAMES,
    )

    load_dotenv("src/metrics/dataset_generation/.env")
    langfuse_client = langfuse.get_client()
    langfuse_client.create_dataset(name=dataset_name)

    for _ in range(number_of_tests):
        input_dto = generator.generate_test_input()
        for mood in MOODS:
            test_input = {
                "users": input_dto.users,
                "payments": input_dto.payments,
                "consumptions": input_dto.consumptions,
                "mood": mood,
            }
            test_output: dict[Any, Any] = {}
            test_meta = {}
            test_meta["created"] = datetime.now(UTC)

            langfuse_client.create_dataset_item(
                dataset_name=dataset_name,
                input=test_input,
                expected_output=test_output,
                metadata=test_meta,
            )
