import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from ..dependencies import get_chat_service, get_current_user
from ..models.user import User
from ..services.chat_service import ChatService, stream_openai
from ..schemas.chat import ChatRequest, ChatResponse, MessageResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("")
async def chat_completion(
    request: ChatRequest,
    service: ChatService = Depends(get_chat_service),
    current_user: User = Depends(get_current_user),
):
    chat = await service.get_or_create_chat(
        current_user.id, request.chat_id, request.message, request.mode, request.model_id
    )
    messages = await service.build_message_history(chat, request.message)
    await service.record_user_message(chat, request.message)

    async def generate():
        full_response = ""
        async for chunk in stream_openai(messages):
            yield chunk
            if chunk.startswith("data: ") and not chunk.startswith("data: [DONE]"):
                data = json.loads(chunk[6:])
                full_response += data.get("content", "")

        await service.record_assistant_message(chat, full_response, request.model_id)

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("", response_model=list[ChatResponse])
async def list_chats(
    service: ChatService = Depends(get_chat_service),
    current_user: User = Depends(get_current_user),
):
    chats = await service.list_chats(current_user.id)
    return [ChatResponse.model_validate(c) for c in chats]


@router.get("/{chat_id}/messages", response_model=list[MessageResponse])
async def get_messages(
    chat_id: str,
    service: ChatService = Depends(get_chat_service),
    current_user: User = Depends(get_current_user),
):
    messages = await service.get_messages(chat_id, current_user.id)
    return [MessageResponse.model_validate(m) for m in messages]


@router.delete("/{chat_id}")
async def delete_chat(
    chat_id: str,
    service: ChatService = Depends(get_chat_service),
    current_user: User = Depends(get_current_user),
):
    await service.delete_chat(chat_id, current_user.id)
    return {"ok": True}
