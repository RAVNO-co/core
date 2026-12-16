from datetime import UTC, datetime
from typing import Any

import rich_click as click
from dotenv import load_dotenv
from langfuse import get_client as get_langfuse_client

from metrics.dataset_generation.generator import TestGenerator
from metrics.dataset_generation.texts import (
    MOODS,
    VARIANT_MEALS,
    VARIANT_NAMES,
)

load_dotenv()


@click.command()
@click.option(
    "-n",
    "--number-of-tests",
    "number_of_tests",
    help="number of tests created",
    type=int,
    required=True,
)
@click.option(
    "-d",
    "--dataset-name",
    "dataset_name",
    help="name of dataset to be created",
    type=str,
    required=True,
)
def generate_dataset_cmd(number_of_tests: int, dataset_name: str) -> None:
    langfuse = get_langfuse_client()
    generator = TestGenerator(
        variant_meals=VARIANT_MEALS,
        variant_names=VARIANT_NAMES,
    )

    langfuse.create_dataset(name=dataset_name)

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

            langfuse.create_dataset_item(
                dataset_name=dataset_name,
                input=test_input,
                expected_output=test_output,
                metadata=test_meta,
            )
