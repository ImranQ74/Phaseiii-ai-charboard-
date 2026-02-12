"""Chat API endpoint implementing the 7-step conversation lifecycle.

Steps:
1. Validate request (message, conversation_id format)
2. Resolve conversation (create new or load existing)
3. Persist user message (before AI invocation)
4. Retrieve conversation history (last 50 messages)
5. Invoke AI agent (pass history + new message)
6. Persist assistant message (with tool_calls JSON)
7. Build and return response
"""

import logging
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.agent import get_agent
from src.database import get_db
from src.dependencies.auth import get_current_user_id
from src.schemas.chat import ChatRequest, ChatResponse
from src.schemas.errors import ErrorDetail, ErrorResponse
from src.services.conversation_service import ConversationService
from src.services.message_service import MessageService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/{user_id}", tags=["chat"])


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Send a message to the AI chat assistant",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request"},
        404: {"model": ErrorResponse, "description": "Conversation not found"},
        503: {"model": ErrorResponse, "description": "AI service unavailable"},
    },
)
async def chat(
    user_id: str,
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id),
):
    """POST /api/{user_id}/chat — 7-step conversation lifecycle."""
    request_id = str(uuid4())

    # Verify the authenticated user matches the URL user_id
    if user_id != token_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access another user's chat",
        )

    # --- Step 1: Validate request ---
    # (Pydantic schema handles message length and conversation_id format validation)

    # --- Step 2: Resolve conversation ---
    if request.conversation_id:
        try:
            conversation = await ConversationService.get_conversation(
                db, request.conversation_id, user_id
            )
        except PermissionError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this conversation",
            )

        if conversation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Conversation not found: {request.conversation_id}",
            )
        conversation_id = conversation.uuid
    else:
        conversation = await ConversationService.create_conversation(db, user_id)
        conversation_id = conversation.uuid

    # --- Step 3: Persist user message (before AI invocation) ---
    await MessageService.create_message(
        db=db,
        conversation_id=conversation_id,
        role="user",
        content=request.message,
    )

    # --- Step 4: Retrieve conversation history (last 50 messages) ---
    messages = await MessageService.list_messages(db, conversation_id, limit=50)
    history = MessageService.format_for_agent(messages)

    # --- Step 5: Invoke AI agent ---
    try:
        agent = get_agent()
        agent_result = await agent.process_message(
            user_id=user_id,
            message=request.message,
            history=history[:-1],  # Exclude the just-added user message (agent adds it)
            db=db,
        )
    except Exception as e:
        logger.error(f"Agent processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is temporarily unavailable. Please try again.",
        )

    # --- Step 6: Persist assistant message (with tool_calls) ---
    tool_calls_data = agent_result.get("tool_calls", [])
    await MessageService.create_message(
        db=db,
        conversation_id=conversation_id,
        role="assistant",
        content=agent_result["message"],
        tool_calls=tool_calls_data if tool_calls_data else None,
    )

    # --- Step 7: Build and return response ---
    return ChatResponse(
        conversation_id=conversation_id,
        message=agent_result["message"],
        tool_calls=tool_calls_data,
        request_id=request_id,
        timestamp=datetime.now(timezone.utc),
    )
