from asyncio import run

from sqlspec import SQLSpec
from sqlspec.adapters.psycopg import PsycopgAsyncConfig

from core.di.container import container

_, config = run(container.get(tuple[SQLSpec, PsycopgAsyncConfig]))
