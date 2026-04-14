from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.schemas.conversations import ConversationSummary, ConversationUpdate
from app.services import conversation_service

router = APIRouter()

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("", response_model=list[ConversationSummary])
def list_conversations(session: SessionDep) -> list[ConversationSummary]:
    return conversation_service.list_conversations(session)


@router.post("", response_model=ConversationSummary, status_code=status.HTTP_201_CREATED)
def create_conversation(session: SessionDep) -> ConversationSummary:
    return conversation_service.create_conversation(session)


@router.patch("/{conversation_id}", response_model=ConversationSummary)
def update_conversation(
    conversation_id: str,
    payload: ConversationUpdate,
    session: SessionDep,
) -> ConversationSummary:
    conversation = conversation_service.get_conversation(session, conversation_id)
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    return conversation_service.update_conversation_title(session, conversation, payload.title)
