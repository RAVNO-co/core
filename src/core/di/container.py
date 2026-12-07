from dishka import make_async_container

from .providers import (
    AgentProvider,
    DatabaseProvider,
    ServicesProvider,
    SettingsProvider,
)

container = make_async_container(
    AgentProvider(),
    DatabaseProvider(),
    ServicesProvider(),
    SettingsProvider(),
)
