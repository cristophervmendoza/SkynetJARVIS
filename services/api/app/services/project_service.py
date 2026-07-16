from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models.project import Project
from ..schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_projects(self, user_id: str) -> list[Project]:
        query = select(Project).where(Project.user_id == user_id).order_by(Project.updated_at.desc())
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def create_project(self, user_id: str, data: ProjectCreate) -> Project:
        project = Project(**data.model_dump(), user_id=user_id)
        self.db.add(project)
        await self.db.commit()
        await self.db.refresh(project)
        return project

    async def get_project(self, project_id: str, user_id: str) -> Project:
        result = await self.db.execute(
            select(Project).where(Project.id == project_id, Project.user_id == user_id)
        )
        project = result.scalar_one_or_none()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        return project

    async def update_project(self, project_id: str, user_id: str, data: ProjectUpdate) -> Project:
        project = await self.get_project(project_id, user_id)

        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(project, key, value)

        await self.db.commit()
        await self.db.refresh(project)
        return project

    async def delete_project(self, project_id: str, user_id: str) -> None:
        project = await self.get_project(project_id, user_id)
        await self.db.delete(project)
        await self.db.commit()
