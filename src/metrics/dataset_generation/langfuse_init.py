import os

from dotenv import load_dotenv
from langfuse import Langfuse


def langfuse_init() -> Langfuse:
    load_dotenv("src/metrics/dataset_generation/.env")

    return Langfuse(
        public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
        secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
        base_url=os.getenv("LANGFUSE_BASE_URL"),
    )
