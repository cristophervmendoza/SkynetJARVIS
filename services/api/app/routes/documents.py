from fastapi import APIRouter, Depends, UploadFile, File

from ..dependencies import get_document_service, get_current_user
from ..models.user import User
from ..services.document_service import DocumentService
from ..schemas.document import DocumentCreate, DocumentResponse

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("", response_model=list[DocumentResponse])
async def list_documents(
    project_id: str | None = None,
    service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    docs = await service.list_documents(current_user.id, project_id)
    return [DocumentResponse.model_validate(d) for d in docs]


@router.post("", response_model=DocumentResponse)
async def create_document(
    data: DocumentCreate,
    service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    doc = await service.create_document(current_user.id, data)
    return DocumentResponse.model_validate(doc)


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    doc = await service.get_document(document_id, current_user.id)
    return DocumentResponse.model_validate(doc)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    doc = await service.upload_document(current_user.id, file)
    return DocumentResponse.model_validate(doc)


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    await service.delete_document(document_id, current_user.id)
    return {"ok": True}
