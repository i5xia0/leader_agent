from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, get_session
from app.schemas.messages import MessageCreate, MessageRead
from app.services import chat_service, conversation_service

router = APIRouter()

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("/{conversation_id}/messages", response_model=list[MessageRead])
def list_messages(conversation_id: str, session: SessionDep) -> list[MessageRead]:
    conversation = conversation_service.get_conversation(session, conversation_id)
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    return conversation_service.list_messages(session, conversation_id)


@router.post("/{conversation_id}/messages/stream")
async def stream_message(
    conversation_id: str,
    payload: MessageCreate,
    session: SessionDep,
) -> StreamingResponse:
    conversation = conversation_service.get_conversation(session, conversation_id)
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    async def event_stream():
        # Create a dedicated session for the generator lifetime.
        # The DI-injected session is closed when the endpoint returns,
        # which happens *before* the stream finishes sending.
        stream_session = SessionLocal()
        try:
            async for chunk in chat_service.stream_reply(
                stream_session, conversation_id, payload.content
            ):
                yield chunk
        finally:
            stream_session.close()

    return StreamingResponse(event_stream(), media_type="application/x-ndjson")
