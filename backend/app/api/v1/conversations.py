"""
Conversation management API endpoints for HelpDeskPro RAG system.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import uuid

from app.core.dependencies import get_database, get_current_active_user
from app.models.schemas import (
    ConversationCreate,
    ConversationResponse,
    ConversationListResponse,
    MessageCreate,
    MessageResponse,
    MessageListResponse,
    ChatRequest,
    ChatResponse
)
from app.models.database import Conversation, Message
from app.core.exceptions import ConversationNotFoundError

router = APIRouter()


@router.post("/", response_model=ConversationResponse, tags=["conversations"])
async def create_conversation(
    conversation_data: ConversationCreate,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> ConversationResponse:
    """
    Create a new conversation.
    
    Args:
        conversation_data: Conversation creation data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Created conversation information
    """
    conversation = Conversation(
        agent_id=current_user["user_id"],
        title=conversation_data.title,
        conversation_context=conversation_data.conversation_context
    )
    
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    
    return ConversationResponse(
        id=conversation.id,
        agent_id=conversation.agent_id,
        title=conversation.title,
        conversation_context=conversation.conversation_context,
        is_active=conversation.is_active,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=0
    )


@router.get("/", response_model=ConversationListResponse, tags=["conversations"])
async def list_conversations(
    page: int = 1,
    limit: int = 20,
    status: Optional[str] = None,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> ConversationListResponse:
    """
    List conversations with pagination and filtering.
    
    Args:
        page: Page number (1-based)
        limit: Number of conversations per page
        status: Filter by conversation status
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        List of conversations with pagination info
    """
    query = db.query(Conversation).filter(Conversation.agent_id == current_user["user_id"])
    
    # Filter by status if provided
    if status == "active":
        query = query.filter(Conversation.is_active == True)
    elif status == "archived":
        query = query.filter(Conversation.is_active == False)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    conversations = query.offset(offset).limit(limit).all()
    
    # Convert to response format
    conversation_responses = []
    for conv in conversations:
        message_count = db.query(Message).filter(Message.conversation_id == conv.id).count()
        conversation_responses.append(ConversationResponse(
            id=conv.id,
            agent_id=conv.agent_id,
            title=conv.title,
            conversation_context=conv.conversation_context,
            is_active=conv.is_active,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=message_count
        ))
    
    return ConversationListResponse(
        conversations=conversation_responses,
        total=total,
        page=page,
        limit=limit
    )


@router.get("/{conversation_id}", response_model=ConversationResponse, tags=["conversations"])
async def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> ConversationResponse:
    """
    Get conversation by ID.
    
    Args:
        conversation_id: Conversation ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Conversation information
        
    Raises:
        HTTPException: If conversation not found
    """
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.agent_id == current_user["user_id"]
    ).first()
    
    if not conversation:
        raise ConversationNotFoundError(conversation_id)
    
    message_count = db.query(Message).filter(Message.conversation_id == conversation.id).count()
    
    return ConversationResponse(
        id=conversation.id,
        agent_id=conversation.agent_id,
        title=conversation.title,
        conversation_context=conversation.conversation_context,
        is_active=conversation.is_active,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=message_count
    )


@router.post("/{conversation_id}/messages", response_model=MessageResponse, tags=["conversations"])
async def send_message(
    conversation_id: str,
    message_data: MessageCreate,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> MessageResponse:
    """
    Send a message to a conversation.
    
    Args:
        conversation_id: Conversation ID
        message_data: Message data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Created message information
        
    Raises:
        HTTPException: If conversation not found
    """
    # Verify conversation exists and belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.agent_id == current_user["user_id"]
    ).first()
    
    if not conversation:
        raise ConversationNotFoundError(conversation_id)
    
    message = Message(
        conversation_id=conversation_id,
        role=message_data.role,
        content=message_data.content,
        message_metadata=message_data.message_metadata
    )
    
    db.add(message)
    db.commit()
    db.refresh(message)
    
    return MessageResponse(
        id=message.id,
        conversation_id=message.conversation_id,
        role=message.role,
        content=message.content,
        metadata=message.metadata,
        created_at=message.created_at
    )


@router.get("/{conversation_id}/messages", response_model=MessageListResponse, tags=["conversations"])
async def get_conversation_messages(
    conversation_id: str,
    page: int = 1,
    limit: int = 50,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> MessageListResponse:
    """
    Get messages from a conversation.
    
    Args:
        conversation_id: Conversation ID
        page: Page number (1-based)
        limit: Number of messages per page
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        List of messages with pagination info
        
    Raises:
        HTTPException: If conversation not found
    """
    # Verify conversation exists and belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.agent_id == current_user["user_id"]
    ).first()
    
    if not conversation:
        raise ConversationNotFoundError(conversation_id)
    
    # Get messages
    query = db.query(Message).filter(Message.conversation_id == conversation_id)
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    messages = query.offset(offset).limit(limit).all()
    
    # Convert to response format
    message_responses = [
        MessageResponse(
            id=msg.id,
            conversation_id=msg.conversation_id,
            role=msg.role,
            content=msg.content,
            message_metadata=msg.message_metadata,
            created_at=msg.created_at
        )
        for msg in messages
    ]
    
    return MessageListResponse(
        messages=message_responses,
        total=total,
        page=page,
        limit=limit
    )


@router.post("/{conversation_id}/chat", response_model=ChatResponse, tags=["conversations"])
async def chat_with_ai(
    conversation_id: str,
    chat_request: ChatRequest,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> ChatResponse:
    """
    Send a message to AI and get response.
    
    Args:
        conversation_id: Conversation ID
        chat_request: Chat request data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        AI response with sources
        
    Raises:
        HTTPException: If conversation not found
    """
    # Verify conversation exists and belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.agent_id == current_user["user_id"]
    ).first()
    
    if not conversation:
        raise ConversationNotFoundError(conversation_id)
    
    # Create user message
    user_message = Message(
        conversation_id=conversation_id,
        role="user",
        content=chat_request.message,
        message_metadata=chat_request.context or {}
    )
    
    db.add(user_message)
    db.commit()
    db.refresh(user_message)
    
    # Process RAG query using background job
    from app.workers.rag_processing import process_rag_query_task
    
    # Start background job for RAG processing
    task = process_rag_query_task.delay(
        conversation_id=conversation_id,
        query=chat_request.message,
        context=chat_request.context
    )
    
    # For now, return a response indicating processing has started
    # In a real implementation, you might want to use WebSockets for real-time updates
    ai_response_content = f"Processing your query: '{chat_request.message}'. Please wait for the AI response..."
    
    # Create AI response message
    ai_message = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=ai_response_content,
        message_metadata={
            "task_id": task.id,
            "status": "processing",
            "query": chat_request.message
        }
    )
    
    db.add(ai_message)
    db.commit()
    db.refresh(ai_message)
    
    return ChatResponse(
        response_id=ai_message.id,
        conversation_id=conversation_id,
        content=ai_response_content,
        sources=[],
        metadata={
            "task_id": task.id,
            "status": "processing",
            "message": "RAG processing started in background"
        },
        created_at=ai_message.created_at
    )
