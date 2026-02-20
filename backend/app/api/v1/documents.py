"""
Document management API endpoints for HelpDeskPro RAG system.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
from datetime import datetime

from app.core.dependencies import get_database, get_current_active_user
from app.models.schemas import (
    DocumentResponse,
    DocumentListResponse,
    DocumentCreate
)
from app.models.database import Document
from app.core.exceptions import DocumentNotFoundError, InvalidFileTypeError, FileTooLargeError

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse, tags=["documents"])
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> DocumentResponse:
    """
    Upload a new document for processing.
    
    Args:
        file: Uploaded file
        title: Document title
        description: Optional document description
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Document information
        
    Raises:
        HTTPException: If file validation fails
    """
    # Validate file type
    allowed_types = ['pdf', 'docx', 'md', 'txt']
    file_extension = file.filename.split('.')[-1].lower() if '.' in file.filename else ''
    
    if file_extension not in allowed_types:
        raise InvalidFileTypeError(file_extension)
    
    # Validate file size (10MB limit)
    max_size = 10 * 1024 * 1024  # 10MB
    file_content = await file.read()
    if len(file_content) > max_size:
        raise FileTooLargeError(len(file_content), max_size)
    
    # Create upload directory if it doesn't exist
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    file_extension = file.filename.split('.')[-1].lower()
    filename = f"{file_id}.{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        buffer.write(file_content)
    
    # Create document record
    document = Document(
        file_name=file.filename,
        content="",  # Will be populated by background job
        file_path=file_path,
        file_type=file_extension.upper(),
        file_size=len(file_content),
        document_metadata={
            "title": title,
            "description": description,
            "owner": current_user["user_id"],
            "upload_time": datetime.utcnow().isoformat()
        },
        status="processing"
    )
    
    db.add(document)
    db.commit()
    db.refresh(document)
    
    # Trigger background job for document processing
    from app.workers.document_processing import process_document_task
    task = process_document_task.delay(str(document.id), file_path)
    
    # Store task ID in document metadata
    document.document_metadata['task_id'] = task.id
    db.commit()
    
    return DocumentResponse(
        id=document.id,
        file_name=document.file_name,
        content=document.content,
        file_path=document.file_path,
        file_type=document.file_type,
        file_size=document.file_size,
        document_metadata=document.document_metadata,
        status=document.status,
        created_at=document.created_at,
        updated_at=document.updated_at
    )


@router.get("/", response_model=DocumentListResponse, tags=["documents"])
async def list_documents(
    page: int = 1,
    limit: int = 20,
    status: Optional[str] = None,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> DocumentListResponse:
    """
    List documents with pagination and filtering.
    
    Args:
        page: Page number (1-based)
        limit: Number of documents per page
        status: Filter by document status
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        List of documents with pagination info
    """
    query = db.query(Document)
    
    # Filter by status if provided
    if status:
        query = query.filter(Document.status == status)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    documents = query.offset(offset).limit(limit).all()
    
    # Convert to response format
    document_responses = [
        DocumentResponse(
            id=doc.id,
            file_name=doc.file_name,
            content=doc.content,
            file_path=doc.file_path,
            file_type=doc.file_type,
            file_size=doc.file_size,
            metadata=doc.metadata,
            status=doc.status,
            created_at=doc.created_at,
            updated_at=doc.updated_at
        )
        for doc in documents
    ]
    
    return DocumentListResponse(
        documents=document_responses,
        total=total,
        page=page,
        limit=limit
    )


@router.get("/{document_id}", response_model=DocumentResponse, tags=["documents"])
async def get_document(
    document_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> DocumentResponse:
    """
    Get document by ID.
    
    Args:
        document_id: Document ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Document information
        
    Raises:
        HTTPException: If document not found
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise DocumentNotFoundError(document_id)
    
    return DocumentResponse(
        id=document.id,
        file_name=document.file_name,
        content=document.content,
        file_path=document.file_path,
        file_type=document.file_type,
        file_size=document.file_size,
        document_metadata=document.document_metadata,
        status=document.status,
        created_at=document.created_at,
        updated_at=document.updated_at
    )


@router.get("/{document_id}/status", tags=["documents"])
async def get_document_status(
    document_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> dict:
    """
    Get document processing status.
    
    Args:
        document_id: Document ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Document processing status
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise DocumentNotFoundError(document_id)
    
    return {
        "document_id": str(document.id),
        "status": document.status,
        "progress": 100 if document.status == "completed" else 50,
        "chunks_created": 0,  # TODO: Get from background job
        "embeddings_generated": 0,  # TODO: Get from background job
        "processing_time": "0s",  # TODO: Calculate from timestamps
        "error": None
    }


@router.delete("/{document_id}", tags=["documents"])
async def delete_document(
    document_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> dict:
    """
    Delete document by ID.
    
    Args:
        document_id: Document ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Deletion confirmation
        
    Raises:
        HTTPException: If document not found
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise DocumentNotFoundError(document_id)
    
    # Delete file from filesystem
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    # Delete from database
    db.delete(document)
    db.commit()
    
    return {"message": "Document deleted successfully", "document_id": document_id}
