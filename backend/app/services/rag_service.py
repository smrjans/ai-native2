"""
RAG (Retrieval-Augmented Generation) service for HelpDeskPro RAG system.
"""

import openai
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime

from app.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStoreService
from app.core.exceptions import RAGServiceError

logger = logging.getLogger(__name__)


class RAGService:
    """Service for Retrieval-Augmented Generation."""
    
    def __init__(self):
        """Initialize RAG service."""
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStoreService()
        self.llm_model = settings.openai_model
        
        # Initialize vector store collection
        self._initialize_vector_store()
    
    def _initialize_vector_store(self):
        """Initialize the vector store collection."""
        try:
            embedding_dim = self.embedding_service.get_embedding_dimension()
            self.vector_store.create_collection(embedding_dim)
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {str(e)}")
            raise RAGServiceError(f"Failed to initialize vector store: {str(e)}")
    
    def process_document(self, document_id: str, content: str, 
                        chunks: List[Dict[str, Any]]) -> bool:
        """
        Process a document and store its chunks in the vector store.
        
        Args:
            document_id: ID of the document
            content: Full document content
            chunks: List of document chunks
            
        Returns:
            True if processing was successful
        """
        try:
            # Generate embeddings for all chunks
            chunk_texts = [chunk['content'] for chunk in chunks]
            embeddings = self.embedding_service.generate_embeddings_batch(chunk_texts)
            
            # Add embeddings to chunks
            for i, chunk in enumerate(chunks):
                chunk['embedding'] = embeddings[i]
                chunk['created_at'] = datetime.utcnow().isoformat()
            
            # Store chunks in vector store
            success = self.vector_store.add_document_chunks(document_id, chunks)
            
            if success:
                logger.info(f"Successfully processed document {document_id} with {len(chunks)} chunks")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to process document {document_id}: {str(e)}")
            raise RAGServiceError(f"Failed to process document: {str(e)}")
    
    def search_documents(self, query: str, top_k: int = 5, 
                        score_threshold: float = 0.7,
                        document_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Search for relevant document chunks.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            score_threshold: Minimum similarity score threshold
            document_filter: Optional document ID to filter by
            
        Returns:
            List of relevant chunks with metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.generate_embedding(query)
            
            # Search vector store
            results = self.vector_store.search_similar(
                query_embedding=query_embedding,
                top_k=top_k,
                score_threshold=score_threshold,
                document_filter=document_filter
            )
            
            logger.info(f"Found {len(results)} relevant chunks for query: {query[:50]}...")
            return results
            
        except Exception as e:
            logger.error(f"Failed to search documents: {str(e)}")
            raise RAGServiceError(f"Failed to search documents: {str(e)}")
    
    def generate_response(self, query: str, context_chunks: List[Dict[str, Any]], 
                         conversation_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Generate a response using RAG.
        
        Args:
            query: User query
            context_chunks: Retrieved context chunks
            conversation_history: Previous conversation messages
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Prepare context from chunks
            context = self._prepare_context(context_chunks)
            
            # Prepare conversation history
            history = self._prepare_conversation_history(conversation_history)
            
            # Generate response using LLM
            response = self._call_llm(query, context, history)
            
            return {
                'response': response,
                'sources': [
                    {
                        'document_id': chunk['document_id'],
                        'chunk_id': chunk['chunk_id'],
                        'content': chunk['content'][:200] + "...",
                        'score': chunk['score']
                    }
                    for chunk in context_chunks
                ],
                'metadata': {
                    'model': self.llm_model,
                    'context_chunks': len(context_chunks),
                    'generated_at': datetime.utcnow().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to generate response: {str(e)}")
            raise RAGServiceError(f"Failed to generate response: {str(e)}")
    
    def query_with_rag(self, query: str, top_k: int = 5, 
                      score_threshold: float = 0.7,
                      document_filter: Optional[str] = None,
                      conversation_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Complete RAG query: search + generate response.
        
        Args:
            query: User query
            top_k: Number of context chunks to retrieve
            score_threshold: Minimum similarity score threshold
            document_filter: Optional document ID to filter by
            conversation_history: Previous conversation messages
            
        Returns:
            Complete RAG response with sources and metadata
        """
        try:
            # Search for relevant chunks
            context_chunks = self.search_documents(
                query=query,
                top_k=top_k,
                score_threshold=score_threshold,
                document_filter=document_filter
            )
            
            if not context_chunks:
                return {
                    'response': "I couldn't find relevant information to answer your question. Please try rephrasing or check if the relevant documents are available.",
                    'sources': [],
                    'metadata': {
                        'model': self.llm_model,
                        'context_chunks': 0,
                        'generated_at': datetime.utcnow().isoformat()
                    }
                }
            
            # Generate response
            return self.generate_response(query, context_chunks, conversation_history)
            
        except Exception as e:
            logger.error(f"Failed to process RAG query: {str(e)}")
            raise RAGServiceError(f"Failed to process RAG query: {str(e)}")
    
    def _prepare_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Prepare context string from chunks."""
        context_parts = []
        
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(f"Source {i} (Score: {chunk['score']:.3f}):\n{chunk['content']}\n")
        
        return "\n".join(context_parts)
    
    def _prepare_conversation_history(self, history: Optional[List[Dict[str, str]]]) -> str:
        """Prepare conversation history for LLM context."""
        if not history:
            return ""
        
        history_parts = []
        for msg in history[-5:]:  # Last 5 messages
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            history_parts.append(f"{role.title()}: {content}")
        
        return "\n".join(history_parts)
    
    def _call_llm(self, query: str, context: str, history: str) -> str:
        """Call the LLM to generate response."""
        try:
            # Prepare system prompt
            system_prompt = f"""You are a helpful AI assistant for customer support agents. 
            Use the provided context to answer questions accurately and helpfully.
            
            Context:
            {context}
            
            Previous conversation:
            {history}
            
            Instructions:
            - Answer based on the provided context
            - Be concise but informative
            - If the context doesn't contain enough information, say so
            - Cite sources when relevant
            - Be professional and helpful"""
            
            # Call OpenAI API
            response = openai.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            raise RAGServiceError(f"Failed to generate response from LLM: {str(e)}")
    
    def delete_document(self, document_id: str) -> bool:
        """
        Delete a document from the vector store.
        
        Args:
            document_id: ID of the document to delete
            
        Returns:
            True if deletion was successful
        """
        try:
            return self.vector_store.delete_document(document_id)
        except Exception as e:
            logger.error(f"Failed to delete document {document_id}: {str(e)}")
            raise RAGServiceError(f"Failed to delete document: {str(e)}")
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check the health of RAG service components.
        
        Returns:
            Dictionary with health status of each component
        """
        try:
            return {
                'embedding_service': True,  # Assume healthy if no exception
                'vector_store': self.vector_store.health_check(),
                'llm_service': bool(settings.openai_api_key),
                'overall': True
            }
        except Exception as e:
            logger.error(f"RAG service health check failed: {str(e)}")
            return {
                'embedding_service': False,
                'vector_store': False,
                'llm_service': False,
                'overall': False,
                'error': str(e)
            }
