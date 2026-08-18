from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.conversation import Conversation, Participant
from app.models.message import Message
from app.schemas.conversation import ConversationOut, ConversationDetailOut, MessageOut
from app.services.parsing.parser_factory import ParserFactory
from app.services.parsing.base_parser import ParseError
from app.services.audit_service import AuditService

router = APIRouter(prefix="/conversations", tags=["conversations"])

MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB


@router.post("/upload", response_model=ConversationDetailOut, status_code=status.HTTP_201_CREATED)
async def upload_conversation(
    title: str = Form(...),
    source: str = Form("custom"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raw = await file.read()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 15MB).")
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        parser = ParserFactory.get_parser(file.filename or "")
        normalized_messages = parser.parse(raw)
    except ParseError as exc:
        AuditService.log(db, current_user.id, "conversation.upload", "failure", str(exc))
        raise HTTPException(status_code=422, detail=str(exc))

    if not normalized_messages:
        raise HTTPException(status_code=422, detail="No valid messages could be parsed from this file.")

    conversation = Conversation(user_id=current_user.id, title=title, source=source, status="uploaded")
    db.add(conversation)
    db.flush()

    participant_cache = {}
    for nm in normalized_messages:
        if nm.sender not in participant_cache:
            p = Participant(conversation_id=conversation.id, name=nm.sender)
            db.add(p)
            db.flush()
            participant_cache[nm.sender] = p.id

    for i, nm in enumerate(normalized_messages):
        db.add(Message(
            conversation_id=conversation.id,
            participant_id=participant_cache[nm.sender],
            message_text=nm.text,
            timestamp=nm.timestamp,
            message_index=i,
        ))

    db.commit()
    db.refresh(conversation)

    AuditService.log(db, current_user.id, "conversation.upload", "success",
                      f"conversation_id={conversation.id}, messages={len(normalized_messages)}")

    return ConversationDetailOut(
        id=conversation.id, title=conversation.title, source=conversation.source,
        status=conversation.status, created_at=conversation.created_at,
        participants=list(participant_cache.keys()), message_count=len(normalized_messages),
    )


@router.get("", response_model=List[ConversationOut])
def list_conversations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.created_at.desc())
        .all()
    )


def _get_owned_conversation(conversation_id: int, db: Session, current_user: User) -> Conversation:
    convo = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    if convo.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this conversation.")
    return convo


@router.get("/{conversation_id}", response_model=ConversationDetailOut)
def get_conversation(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    convo = _get_owned_conversation(conversation_id, db, current_user)
    participants = [p.name for p in convo.participants]
    message_count = db.query(Message).filter(Message.conversation_id == convo.id).count()
    return ConversationDetailOut(
        id=convo.id, title=convo.title, source=convo.source, status=convo.status,
        created_at=convo.created_at, participants=participants, message_count=message_count,
    )


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    convo = _get_owned_conversation(conversation_id, db, current_user)
    db.delete(convo)
    db.commit()
    AuditService.log(db, current_user.id, "conversation.delete", "success", f"conversation_id={conversation_id}")
    return None
