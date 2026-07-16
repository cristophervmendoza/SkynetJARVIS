from fastapi import HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models.document import Document
from ..schemas.document import DocumentCreate


class DocumentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_documents(self, user_id: str, project_id: str | None) -> list[Document]:
        query = select(Document).where(Document.user_id == user_id).order_by(Document.updated_at.desc())
        if project_id:
            query = query.where(Document.project_id == project_id)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def create_document(self, user_id: str, data: DocumentCreate) -> Document:
        doc = Document(**data.model_dump(), user_id=user_id)
        self.db.add(doc)
        await self.db.commit()
        await self.db.refresh(doc)
        return doc

    async def get_document(self, document_id: str, user_id: str) -> Document:
        result = await self.db.execute(
            select(Document).where(Document.id == document_id, Document.user_id == user_id)
        )
        doc = result.scalar_one_or_none()
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        return doc

    async def upload_document(self, user_id: str, file: UploadFile) -> Document:
        # TODO: only decodes as UTF-8 text. Binary formats (PDF, DOCX) will be
        # corrupted by this decode. No parser exists yet for those formats.
        content = await file.read()
        text_content = content.decode("utf-8", errors="replace")

        doc = Document(
            title=file.filename or "Untitled",
            content=text_content,
            content_type=file.filename.rsplit(".", 1)[-1] if file.filename else "txt",
            file_size=len(content),
            user_id=user_id,
        )
        self.db.add(doc)
        await self.db.commit()
        await self.db.refresh(doc)
        return doc

    async def delete_document(self, document_id: str, user_id: str) -> None:
        result = await self.db.execute(
            select(Document).where(Document.id == document_id, Document.user_id == user_id)
        )
        doc = result.scalar_one_or_none()
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        await self.db.delete(doc)
        await self.db.commit()
