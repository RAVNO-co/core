from asyncio import run

from sqlspec.adapters.psycopg import PsycopgAsyncConfig

from core.di.container import container

config = run(container.get(PsycopgAsyncConfig))
