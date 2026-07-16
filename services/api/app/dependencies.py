from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .core.database import get_db
from .core.security import get_current_user as get_current_user  # re-exported for routes
from .services.auth_service import AuthService
from .services.chat_service import ChatService
from .services.project_service import ProjectService
from .services.document_service import DocumentService
from .services.agent_service import AgentService
from .services.settings_service import SettingsService


def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_chat_service(db: AsyncSession = Depends(get_db)) -> ChatService:
    return ChatService(db)


def get_project_service(db: AsyncSession = Depends(get_db)) -> ProjectService:
    return ProjectService(db)


def get_document_service(db: AsyncSession = Depends(get_db)) -> DocumentService:
    return DocumentService(db)


def get_agent_service(db: AsyncSession = Depends(get_db)) -> AgentService:
    return AgentService(db)


def get_settings_service() -> SettingsService:
    return SettingsService()
