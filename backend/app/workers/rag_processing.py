"""
RAG processing background tasks for HelpDeskPro RAG system.
"""

import logging
from typing import Dict, Any, List
from celery import current_task
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

from app.workers.celery_app import celery_app
from app.services.rag_service import RAGService
from app.models.database import Message, Conversation
from app.config import settings

logger = logging.getLogger(__name__)

# Database setup for workers
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@celery_app.task(bind=True, name="process_rag_query")
def process_rag_query_task(self, conversation_id: str, query: str, 
                          context: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Background task to process a RAG query.
    
    Args:
        conversation_id: ID of the conversation
        query: User query
        context: Additional context for the query
        
    Returns:
        Dictionary with RAG response
    """
    try:
        # Update task status
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Processing RAG query", "progress": 10}
        )
        
        # Initialize RAG service
        rag_service = RAGService()
        
        # Update progress
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Searching for relevant documents", "progress": 30}
        )
        
        # Get conversation history
        db = SessionLocal()
        try:
            conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
            if not conversation:
                raise Exception(f"Conversation {conversation_id} not found")
            
            # Get recent messages for context
            recent_messages = db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).order_by(Message.created_at.desc()).limit(10).all()
            
            conversation_history = [
                {
                    "role": msg.role,
                    "content": msg.content
                }
                for msg in reversed(recent_messages)
            ]
            
        finally:
            db.close()
        
        # Update progress
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Generating response", "progress": 60}
        )
        
        # Process RAG query
        rag_response = rag_service.query_with_rag(
            query=query,
            top_k=context.get('top_k', 5) if context else 5,
            score_threshold=context.get('score_threshold', 0.7) if context else 0.7,
            document_filter=context.get('document_filter') if context else None,
            conversation_history=conversation_history
        )
        
        # Update progress
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Saving response", "progress": 80}
        )
        
        # Save response to database
        db = SessionLocal()
        try:
            # Create AI response message
            ai_message = Message(
                conversation_id=conversation_id,
                role="assistant",
                content=rag_response['response'],
                message_metadata={
                    "sources": rag_response['sources'],
                    "metadata": rag_response['metadata'],
                    "rag_processing": True
                }
            )
            
            db.add(ai_message)
            db.commit()
            
            logger.info(f"Successfully processed RAG query for conversation {conversation_id}")
            
            return {
                "status": "completed",
                "conversation_id": conversation_id,
                "response": rag_response['response'],
                "sources": rag_response['sources'],
                "metadata": rag_response['metadata']
            }
            
        finally:
            db.close()
        
    except Exception as e:
        logger.error(f"RAG query processing failed for conversation {conversation_id}: {str(e)}")
        
        # Update task status
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e), "message": "RAG query processing failed"}
        )
        
        raise


@celery_app.task(bind=True, name="batch_process_queries")
def batch_process_queries_task(self, queries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Background task to process multiple RAG queries in batch.
    
    Args:
        queries: List of query dictionaries with conversation_id and query
        
    Returns:
        Dictionary with batch processing results
    """
    try:
        results = []
        rag_service = RAGService()
        
        for i, query_data in enumerate(queries):
            # Update progress
            progress = int((i / len(queries)) * 100)
            current_task.update_state(
                state="PROCESSING",
                meta={"message": f"Processing query {i+1}/{len(queries)}", "progress": progress}
            )
            
            try:
                # Process individual query
                result = process_rag_query_task.delay(
                    query_data['conversation_id'],
                    query_data['query'],
                    query_data.get('context')
                ).get()
                
                results.append({
                    "conversation_id": query_data['conversation_id'],
                    "status": "completed",
                    "result": result
                })
                
            except Exception as e:
                logger.error(f"Failed to process query {i+1}: {str(e)}")
                results.append({
                    "conversation_id": query_data['conversation_id'],
                    "status": "failed",
                    "error": str(e)
                })
        
        return {
            "status": "completed",
            "total_queries": len(queries),
            "successful": len([r for r in results if r['status'] == 'completed']),
            "failed": len([r for r in results if r['status'] == 'failed']),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Batch query processing failed: {str(e)}")
        
        # Update task status
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e), "message": "Batch query processing failed"}
        )
        
        raise


@celery_app.task(bind=True, name="update_embeddings")
def update_embeddings_task(self, document_id: str) -> Dict[str, Any]:
    """
    Background task to update embeddings for a document.
    
    Args:
        document_id: ID of the document to update
        
    Returns:
        Dictionary with update results
    """
    try:
        # Update task status
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Updating document embeddings", "progress": 10}
        )
        
        # Initialize services
        rag_service = RAGService()
        
        # Get document from database
        db = SessionLocal()
        try:
            document = db.query(Document).filter(Document.id == document_id).first()
            if not document:
                raise Exception(f"Document {document_id} not found")
            
            # Get document chunks
            chunks = db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).all()
            
            if not chunks:
                raise Exception(f"No chunks found for document {document_id}")
            
            # Prepare chunks for processing
            chunk_data = []
            for chunk in chunks:
                chunk_data.append({
                    'id': chunk.chunk_index,
                    'content': chunk.content,
                    'metadata': chunk.metadata or {}
                })
            
        finally:
            db.close()
        
        # Update progress
        current_task.update_state(
            state="PROCESSING",
            meta={"message": "Regenerating embeddings", "progress": 50}
        )
        
        # Delete existing embeddings
        rag_service.delete_document(document_id)
        
        # Process document with new embeddings
        success = rag_service.process_document(
            document_id=document_id,
            content=document.content,
            chunks=chunk_data
        )
        
        if success:
            logger.info(f"Successfully updated embeddings for document {document_id}")
            
            return {
                "status": "completed",
                "document_id": document_id,
                "chunks_updated": len(chunk_data)
            }
        else:
            raise Exception("Failed to update embeddings")
        
    except Exception as e:
        logger.error(f"Embedding update failed for document {document_id}: {str(e)}")
        
        # Update task status
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e), "message": "Embedding update failed"}
        )
        
        raise










