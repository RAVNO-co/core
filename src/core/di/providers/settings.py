from dishka import Provider, Scope, provide

from core.settings import AgentSettings, DatabaseSettings, OpenRouterSettings


class SettingsProvider(Provider):
    scope = Scope.APP

    @provide
    @staticmethod
    def get_database_settings() -> DatabaseSettings:
        return DatabaseSettings()

    @provide
    @staticmethod
    def get_agent_settings() -> AgentSettings:
        return AgentSettings()

    @provide
    @staticmethod
    def get_open_router_settings() -> OpenRouterSettings:
        return OpenRouterSettings()
