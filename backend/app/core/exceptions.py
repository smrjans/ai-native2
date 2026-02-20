"""
Custom exception classes for the application.
"""

from fastapi import HTTPException, status


class HelpDeskProException(Exception):
    """Base exception for HelpDeskPro application."""
    
    def __init__(self, message: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class DocumentNotFoundError(HelpDeskProException):
    """Exception raised when document is not found."""
    
    def __init__(self, document_id: str):
        super().__init__(
            f"Document with ID {document_id} not found",
            status.HTTP_404_NOT_FOUND
        )


class ConversationNotFoundError(HelpDeskProException):
    """Exception raised when conversation is not found."""
    
    def __init__(self, conversation_id: str):
        super().__init__(
            f"Conversation with ID {conversation_id} not found",
            status.HTTP_404_NOT_FOUND
        )


class InvalidFileTypeError(HelpDeskProException):
    """Exception raised when file type is not supported."""
    
    def __init__(self, file_type: str):
        super().__init__(
            f"File type {file_type} is not supported",
            status.HTTP_400_BAD_REQUEST
        )


class FileTooLargeError(HelpDeskProException):
    """Exception raised when file is too large."""
    
    def __init__(self, file_size: int, max_size: int):
        super().__init__(
            f"File size {file_size} bytes exceeds maximum allowed size {max_size} bytes",
            status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
        )


class VectorDatabaseError(HelpDeskProException):
    """Exception raised when vector database operation fails."""
    
    def __init__(self, message: str):
        super().__init__(
            f"Vector database error: {message}",
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class VectorStoreError(HelpDeskProException):
    """Exception raised when vector store operations fail."""
    
    def __init__(self, message: str):
        super().__init__(
            f"Vector store error: {message}",
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class DocumentProcessingError(HelpDeskProException):
    """Exception raised when document processing fails."""
    
    def __init__(self, message: str):
        super().__init__(
            f"Document processing error: {message}",
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class UnsupportedFileTypeError(HelpDeskProException):
    """Exception raised when file type is not supported."""
    
    def __init__(self, file_type: str):
        super().__init__(
            f"File type '{file_type}' is not supported",
            status.HTTP_400_BAD_REQUEST
        )


class EmbeddingGenerationError(HelpDeskProException):
    """Exception raised when embedding generation fails."""
    
    def __init__(self, message: str):
        super().__init__(
            f"Embedding generation error: {message}",
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class RAGServiceError(HelpDeskProException):
    """Exception raised when RAG service fails."""
    
    def __init__(self, message: str):
        super().__init__(
            f"RAG service error: {message}",
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class ExternalAPIError(HelpDeskProException):
    """Exception raised when external API call fails."""
    
    def __init__(self, service: str, message: str):
        super().__init__(
            f"External API error ({service}): {message}",
            status.HTTP_502_BAD_GATEWAY
        )


class BackgroundJobError(HelpDeskProException):
    """Exception raised when background job fails."""
    
    def __init__(self, job_id: str, message: str):
        super().__init__(
            f"Background job error (ID: {job_id}): {message}",
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )
