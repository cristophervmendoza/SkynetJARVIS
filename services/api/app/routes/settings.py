from fastapi import APIRouter, Depends

from ..dependencies import get_settings_service
from ..services.settings_service import SettingsService
from ..schemas.settings import ModelConfigUpdate

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/models")
async def get_model_config(service: SettingsService = Depends(get_settings_service)):
    return service.get_model_config()


@router.put("/models")
async def update_model_config(
    config: ModelConfigUpdate,
    service: SettingsService = Depends(get_settings_service),
):
    return service.update_model_config(config)


@router.get("/providers")
async def list_providers(service: SettingsService = Depends(get_settings_service)):
    return service.list_providers()
