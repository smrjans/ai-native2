"""
Configuration management for the HelpDeskPro RAG application.
"""

from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "HelpDeskPro RAG API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = Field(
        default="postgresql://admin:password@localhost:5432/helpdeskpro",
        description="PostgreSQL database URL"
    )
    
    # Qdrant Vector Database
    qdrant_url: str = Field(
        default="http://localhost:6333",
        description="Qdrant vector database URL"
    )
    qdrant_collection: str = Field(
        default="documents",
        description="Qdrant collection name for document embeddings"
    )
    
    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379",
        description="Redis URL for caching and job queue"
    )
    
    # OpenAI
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key for LLM and embeddings"
    )
    openai_model: str = Field(
        default="gpt-4",
        description="OpenAI model for response generation"
    )
    embedding_model: str = Field(
        default="text-embedding-ada-002",
        description="OpenAI model for text embeddings"
    )
    
    # Security
    secret_key: str = Field(
        default="your-secret-key-change-in-production",
        description="Secret key for JWT token signing"
    )
    algorithm: str = Field(
        default="HS256",
        description="JWT algorithm"
    )
    access_token_expire_minutes: int = Field(
        default=30,
        description="Access token expiration time in minutes"
    )
    
    # CORS
    allowed_origins: List[str] = Field(
        default=["http://localhost:8501", "http://localhost:3000"],
        description="Allowed CORS origins"
    )
    
    # File Upload
    max_file_size: int = Field(
        default=10 * 1024 * 1024,  # 10MB
        description="Maximum file size in bytes"
    )
    allowed_file_types: List[str] = Field(
        default=["pdf", "docx", "md", "txt"],
        description="Allowed file types for upload"
    )
    
    # RAG Configuration
    chunk_size: int = Field(
        default=1000,
        description="Text chunk size for document processing"
    )
    chunk_overlap: int = Field(
        default=200,
        description="Text chunk overlap for document processing"
    )
    max_tokens: int = Field(
        default=500,
        description="Maximum tokens for LLM response"
    )
    temperature: float = Field(
        default=0.7,
        description="Temperature for LLM response generation"
    )
    top_k: int = Field(
        default=5,
        description="Number of top documents to retrieve"
    )
    
    # External APIs
    enterprise_search_url: Optional[str] = Field(
        default=None,
        description="External enterprise search API URL"
    )
    escalation_service_url: Optional[str] = Field(
        default=None,
        description="External expert escalation service URL"
    )
    
    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()



