"""
Document processing background tasks for HelpDeskPro RAG system.
"""

import os
import logging
from typing import Dict, Any
from celery import current_task
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

from app.workers.celery_app import celery_app
from app.services.document_processor import DocumentProcessor
from app.services.rag_service import RAGService
from app.models.database import Document, DocumentChunk, Base
from app.config import settings

logger = logging.getLogger(__name__)

# Database setup for workers
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@celery_app.task(bind=True, name="process_document")
def process_document_task(self, document_id: str, file_path: str) -> Dict[str, Any]:
    """
    Background task to process a document.
    
    Args:
        document_id: ID of the document to process
        file_path: Path to the document file
        
    Returns:
        Dictionary with processing results
    """
    try:
        # Update task status
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Starting document processing", "progress": 10}
        )
        
        # Initialize services
        document_processor = DocumentProcessor()
        rag_service = RAGService()
        
        # Update progress
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Extracting content from document", "progress": 20}
        )
        
        # Process document
        processing_result = document_processor.process_document(document_id, file_path)
        
        # Update progress
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Generating embeddings", "progress": 60}
        )
        
        # Store in vector database
        rag_service.process_document(
            document_id=document_id,
            content=processing_result['content'],
            chunks=processing_result['chunks']
        )
        
        # Update progress
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Saving to database", "progress": 80}
        )
        
        # Save to database
        db = SessionLocal()
        try:
            # Update document status
            document = db.query(Document).filter(Document.id == document_id).first()
            if document:
                document.content = processing_result['content']
                document.status = "completed"
                document.document_metadata.update(processing_result['metadata'])
                
                # Create document chunks
                chunks = document_processor.create_document_chunks(document_id, processing_result['chunks'])
                for chunk in chunks:
                    db.add(chunk)
                
                db.commit()
                
                logger.info(f"Successfully processed document {document_id}")
                
                return {
                    "status": "completed",
                    "document_id": document_id,
                    "chunks_created": len(processing_result['chunks']),
                    "content_length": len(processing_result['content']),
                    "metadata": processing_result['metadata']
                }
            else:
                raise Exception(f"Document {document_id} not found")
                
        finally:
            db.close()
        
    except Exception as e:
        logger.error(f"Document processing failed for {document_id}: {str(e)}")
        
        # Update document status to failed
        db = SessionLocal()
        try:
            document = db.query(Document).filter(Document.id == document_id).first()
            if document:
                document.status = "failed"
                document.document_metadata['error'] = str(e)
                db.commit()
        finally:
            db.close()
        
        # Update task status
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e), "message": "Document processing failed"}
        )
        
        raise


@celery_app.task(bind=True, name="delete_document")
def delete_document_task(self, document_id: str) -> Dict[str, Any]:
    """
    Background task to delete a document and its chunks.
    
    Args:
        document_id: ID of the document to delete
        
    Returns:
        Dictionary with deletion results
    """
    try:
        # Update task status
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Deleting document from vector store", "progress": 30}
        )
        
        # Delete from vector store
        rag_service = RAGService()
        rag_service.delete_document(document_id)
        
        # Update progress
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Deleting document from database", "progress": 70}
        )
        
        # Delete from database
        db = SessionLocal()
        try:
            # Delete document chunks
            db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).delete()
            
            # Delete document
            document = db.query(Document).filter(Document.id == document_id).first()
            if document:
                # Delete file from filesystem
                if os.path.exists(document.file_path):
                    os.remove(document.file_path)
                
                db.delete(document)
                db.commit()
                
                logger.info(f"Successfully deleted document {document_id}")
                
                return {
                    "status": "completed",
                    "document_id": document_id,
                    "message": "Document deleted successfully"
                }
            else:
                raise Exception(f"Document {document_id} not found")
                
        finally:
            db.close()
        
    except Exception as e:
        logger.error(f"Document deletion failed for {document_id}: {str(e)}")
        
        # Update task status
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e), "message": "Document deletion failed"}
        )
        
        raise


@celery_app.task(bind=True, name="reprocess_document")
def reprocess_document_task(self, document_id: str) -> Dict[str, Any]:
    """
    Background task to reprocess a document.
    
    Args:
        document_id: ID of the document to reprocess
        
    Returns:
        Dictionary with reprocessing results
    """
    try:
        db = SessionLocal()
        try:
            # Get document
            document = db.query(Document).filter(Document.id == document_id).first()
            if not document:
                raise Exception(f"Document {document_id} not found")
            
            file_path = document.file_path
            
        finally:
            db.close()
        
        # Delete existing chunks
        rag_service = RAGService()
        rag_service.delete_document(document_id)
        
        # Process document again
        return process_document_task.delay(document_id, file_path).get()
        
    except Exception as e:
        logger.error(f"Document reprocessing failed for {document_id}: {str(e)}")
        
        # Update task status
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e), "message": "Document reprocessing failed"}
        )
        
        raise










