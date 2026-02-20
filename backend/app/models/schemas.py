"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


# Base schemas
class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }


# Document schemas
class DocumentBase(BaseSchema):
    """Base document schema."""
    file_name: str = Field(..., description="Name of the uploaded file")
    file_type: str = Field(..., description="Type of the file (PDF, DOCX, Markdown)")
    file_size: int = Field(..., description="Size of the file in bytes")
    document_metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class DocumentCreate(DocumentBase):
    """Schema for creating a new document."""
    content: str = Field(..., description="Extracted content from the file")
    file_path: str = Field(..., description="Path to the stored file")


class DocumentResponse(DocumentBase):
    """Schema for document response."""
    id: UUID
    content: str
    file_path: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None


class DocumentListResponse(BaseSchema):
    """Schema for document list response."""
    documents: List[DocumentResponse]
    total: int
    page: int
    limit: int


# Conversation schemas
class ConversationBase(BaseSchema):
    """Base conversation schema."""
    title: str = Field(..., description="Title of the conversation")
    agent_id: UUID = Field(..., description="ID of the agent")


class ConversationCreate(ConversationBase):
    """Schema for creating a new conversation."""
    conversation_context: Dict[str, Any] = Field(default_factory=dict, description="Initial context")


class ConversationResponse(ConversationBase):
    """Schema for conversation response."""
    id: UUID
    conversation_context: Dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    message_count: int = Field(default=0, description="Number of messages in conversation")


class ConversationListResponse(BaseSchema):
    """Schema for conversation list response."""
    conversations: List[ConversationResponse]
    total: int
    page: int
    limit: int


# Message schemas
class MessageBase(BaseSchema):
    """Base message schema."""
    role: str = Field(..., description="Role of the message sender (user, assistant, system)")
    content: str = Field(..., description="Content of the message")


class MessageCreate(MessageBase):
    """Schema for creating a new message."""
    conversation_id: UUID = Field(..., description="ID of the conversation")
    message_metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class MessageResponse(MessageBase):
    """Schema for message response."""
    id: UUID
    conversation_id: UUID
    message_metadata: Dict[str, Any]
    created_at: datetime


class MessageListResponse(BaseSchema):
    """Schema for message list response."""
    messages: List[MessageResponse]
    total: int
    page: int
    limit: int


# Feedback schemas
class FeedbackBase(BaseSchema):
    """Base feedback schema."""
    rating: str = Field(..., description="Rating (HELPFUL or NOT_HELPFUL)")
    query: str = Field(..., description="Original query that was rated")
    ai_response: str = Field(..., description="AI response that was rated")
    sources: List[Dict[str, Any]] = Field(default_factory=list, description="Sources used for the response")


class FeedbackCreate(FeedbackBase):
    """Schema for creating new feedback."""
    conversation_id: UUID = Field(..., description="ID of the conversation")
    response_id: UUID = Field(..., description="ID of the response message")
    comments: Optional[str] = Field(None, description="Additional comments")


class FeedbackResponse(FeedbackBase):
    """Schema for feedback response."""
    id: UUID
    conversation_id: UUID
    response_id: UUID
    comments: Optional[str]
    created_at: datetime


class FeedbackListResponse(BaseSchema):
    """Schema for feedback list response."""
    feedback: List[FeedbackResponse]
    total: int
    page: int
    limit: int


# Escalation schemas
class EscalationBase(BaseSchema):
    """Base escalation schema."""
    query: str = Field(..., description="Query that needs escalation")
    status: str = Field(default="pending", description="Status of the escalation")


class EscalationCreate(EscalationBase):
    """Schema for creating new escalation."""
    feedback_id: UUID = Field(..., description="ID of the feedback that triggered escalation")
    expert_notes: Optional[str] = Field(None, description="Notes from expert")


class EscalationResponse(EscalationBase):
    """Schema for escalation response."""
    id: UUID
    feedback_id: UUID
    expert_notes: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime] = None


class EscalationListResponse(BaseSchema):
    """Schema for escalation list response."""
    escalations: List[EscalationResponse]
    total: int
    page: int
    limit: int


# Search schemas
class SearchRequest(BaseSchema):
    """Schema for search request."""
    query: str = Field(..., description="Search query")
    top_k: int = Field(default=5, description="Number of top results to return")
    filters: Optional[Dict[str, Any]] = Field(None, description="Search filters")


class SearchResult(BaseSchema):
    """Schema for search result."""
    id: str = Field(..., description="Document chunk ID")
    content: str = Field(..., description="Content of the chunk")
    score: float = Field(..., description="Relevance score")
    metadata: Dict[str, Any] = Field(..., description="Document metadata")


class SearchResponse(BaseSchema):
    """Schema for search response."""
    query: str
    results: List[SearchResult]
    total_results: int
    search_time: float


# Chat schemas
class ChatRequest(BaseSchema):
    """Schema for chat request."""
    message: str = Field(..., description="User message")
    conversation_id: Optional[UUID] = Field(None, description="Conversation ID (optional)")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class ChatResponse(BaseSchema):
    """Schema for chat response."""
    response_id: UUID
    conversation_id: UUID
    content: str
    sources: List[Dict[str, Any]] = Field(default_factory=list, description="Sources used")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Response metadata")
    created_at: datetime


# Authentication schemas
class UserLogin(BaseSchema):
    """Schema for user login."""
    email: str = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class UserRegister(BaseSchema):
    """Schema for user registration."""
    email: str = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password (min 8 characters)")
    name: str = Field(..., description="User full name")


class TokenResponse(BaseSchema):
    """Schema for token response."""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    user_id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")


class UserResponse(BaseSchema):
    """Schema for user response."""
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    name: str = Field(..., description="User name")
    role: str = Field(..., description="User role")
    created_at: str = Field(..., description="User creation timestamp")


# Validation methods
@validator('rating')
def validate_rating(cls, v):
    """Validate feedback rating."""
    if v not in ['HELPFUL', 'NOT_HELPFUL']:
        raise ValueError('Rating must be either HELPFUL or NOT_HELPFUL')
    return v


@validator('role')
def validate_role(cls, v):
    """Validate message role."""
    if v not in ['user', 'assistant', 'system']:
        raise ValueError('Role must be user, assistant, or system')
    return v


@validator('file_type')
def validate_file_type(cls, v):
    """Validate file type."""
    allowed_types = ['PDF', 'DOCX', 'Markdown', 'TXT']
    if v.upper() not in allowed_types:
        raise ValueError(f'File type must be one of {allowed_types}')
    return v.upper()
