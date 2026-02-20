"""
SQLAlchemy database models.
"""

from sqlalchemy import Column, String, DateTime, Text, JSON, Boolean, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from datetime import datetime
from typing import Optional, Dict, Any

from app.database import Base


class Document(Base):
    """Document model for storing uploaded files and metadata."""
    
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_name = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # PDF, DOCX, Markdown
    file_size = Column(Integer, nullable=False)
    document_metadata = Column(JSON, default={})  # upload_time, owner, etc.
    status = Column(String(50), default="processing")  # processing, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Document(id={self.id}, file_name='{self.file_name}', status='{self.status}')>"


class Conversation(Base):
    """Conversation model for managing chat threads."""
    
    __tablename__ = "conversations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), nullable=False)
    title = Column(String(255), nullable=False)
    conversation_context = Column(JSON, default={})
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Conversation(id={self.id}, agent_id={self.agent_id}, title='{self.title}')>"


class Message(Base):
    """Message model for storing chat messages."""
    
    __tablename__ = "messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    role = Column(String(50), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    message_metadata = Column(JSON, default={})  # sources, confidence, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    
    def __repr__(self) -> str:
        return f"<Message(id={self.id}, role='{self.role}', conversation_id={self.conversation_id}')>"


class DocumentChunk(Base):
    """DocumentChunk model for storing document chunks."""
    
    __tablename__ = "document_chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    content = Column(Text, nullable=False)
    chunk_index = Column(String(50), nullable=False)  # chunk identifier
    chunk_metadata = Column(JSON, default={})  # position, length, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="chunks")
    
    def __repr__(self) -> str:
        return f"<DocumentChunk(id={self.id}, document_id={self.document_id}, chunk_index='{self.chunk_index}')>"


class Feedback(Base):
    """Feedback model for storing user feedback on responses."""
    
    __tablename__ = "feedback"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), nullable=False)
    response_id = Column(UUID(as_uuid=True), nullable=False)
    rating = Column(String(20), nullable=False)  # HELPFUL, NOT_HELPFUL
    query = Column(Text, nullable=False)
    sources = Column(JSON, default=[])  # Retrieved document sources
    ai_response = Column(Text, nullable=False)
    comments = Column(Text, nullable=True)  # Optional additional comments
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    escalations = relationship("Escalation", back_populates="feedback", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Feedback(id={self.id}, rating='{self.rating}', conversation_id={self.conversation_id}')>"


class Escalation(Base):
    """Escalation model for tracking unresolved queries."""
    
    __tablename__ = "escalations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    feedback_id = Column(UUID(as_uuid=True), ForeignKey("feedback.id"), nullable=False)
    query = Column(Text, nullable=False)
    status = Column(String(50), default="pending")  # pending, in_progress, resolved
    expert_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    feedback = relationship("Feedback", back_populates="escalations")
    
    def __repr__(self) -> str:
        return f"<Escalation(id={self.id}, status='{self.status}', feedback_id={self.feedback_id}')>"
