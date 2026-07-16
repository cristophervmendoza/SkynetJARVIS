import json
from typing import AsyncGenerator
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

from ..models.chat import Chat, Message

SYSTEM_PROMPT = "You are Nexa AI, an all-in-one AI assistant."


async def stream_openai(messages: list[dict], model: str = "gpt-4o-mini") -> AsyncGenerator[str, None]:
    client = AsyncOpenAI()
    stream = await client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,
    )
    async for chunk in stream:
        if chunk.choices[0].delta.content:
            yield f"data: {json.dumps({'content': chunk.choices[0].delta.content})}\n\n"
    yield "data: [DONE]\n\n"


async def stream_anthropic(messages: list[dict], model: str = "claude-sonnet-4-20250514") -> AsyncGenerator[str, None]:
    client = AsyncAnthropic()
    async with client.messages.stream(
        model=model,
        max_tokens=4096,
        messages=messages,
    ) as stream:
        async for text in stream.text_stream:
            yield f"data: {json.dumps({'content': text})}\n\n"
    yield "data: [DONE]\n\n"


class ChatService:
    # TODO: this talks to OpenAI/Anthropic directly instead of delegating to
    # services/ai-orchestrator, which exists specifically to route between
    # providers. Left as-is per explicit decision (2026-07-16): moving logic
    # only, not changing behavior or wiring new integrations in this pass.

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_or_create_chat(self, user_id: str, chat_id: str | None, request_message: str, mode: str, model_id: str | None) -> Chat:
        if chat_id:
            result = await self.db.execute(
                select(Chat).where(Chat.id == chat_id, Chat.user_id == user_id)
            )
            chat = result.scalar_one_or_none()
            if not chat:
                raise HTTPException(status_code=404, detail="Chat not found")
            return chat

        chat = Chat(
            title=request_message[:50],
            mode=mode,
            model_id=model_id,
            user_id=user_id,
        )
        self.db.add(chat)
        await self.db.commit()
        await self.db.refresh(chat)
        return chat

    async def build_message_history(self, chat: Chat, new_message: str) -> list[dict]:
        result = await self.db.execute(
            select(Message).where(Message.chat_id == chat.id).order_by(Message.created_at)
        )
        history = result.scalars().all()

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": new_message})
        return messages

    async def record_user_message(self, chat: Chat, content: str) -> None:
        user_msg = Message(chat_id=chat.id, role="user", content=content)
        self.db.add(user_msg)
        chat.message_count += 1
        await self.db.commit()

    async def record_assistant_message(self, chat: Chat, content: str, model_id: str | None) -> None:
        if not content:
            return
        assistant_msg = Message(
            chat_id=chat.id, role="assistant", content=content,
            model_id=model_id or "gpt-4o-mini",
        )
        self.db.add(assistant_msg)
        await self.db.commit()

    async def list_chats(self, user_id: str) -> list[Chat]:
        query = select(Chat).where(Chat.user_id == user_id).order_by(Chat.updated_at.desc())
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_messages(self, chat_id: str, user_id: str) -> list[Message]:
        result = await self.db.execute(
            select(Chat).where(Chat.id == chat_id, Chat.user_id == user_id)
        )
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Chat not found")

        result = await self.db.execute(
            select(Message).where(Message.chat_id == chat_id).order_by(Message.created_at)
        )
        return list(result.scalars().all())

    async def delete_chat(self, chat_id: str, user_id: str) -> None:
        result = await self.db.execute(
            select(Chat).where(Chat.id == chat_id, Chat.user_id == user_id)
        )
        chat = result.scalar_one_or_none()
        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")
        await self.db.delete(chat)
        await self.db.commit()
