from ..core.config import DEFAULT_MODEL_CONFIG, PROVIDER_CATALOG
from ..schemas.settings import ModelConfigUpdate


class SettingsService:
    # TODO: update_model_config() does not persist anything - it echoes the
    # input back without writing to a DB or config store. There is no table
    # backing per-user model preferences yet. Moved as-is, no persistence added.

    def get_model_config(self) -> dict:
        return DEFAULT_MODEL_CONFIG

    def update_model_config(self, config: ModelConfigUpdate) -> dict:
        return config.model_dump()

    def list_providers(self) -> dict:
        return PROVIDER_CATALOG
