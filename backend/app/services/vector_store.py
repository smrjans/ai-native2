"""
Vector store service for HelpDeskPro RAG system using Qdrant.
"""

import uuid
from typing import List, Dict, Any, Optional, Tuple
import logging
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from qdrant_client.http.exceptions import UnexpectedResponse

from app.config import settings
from app.core.exceptions import VectorStoreError

logger = logging.getLogger(__name__)


class VectorStoreService:
    """Service for managing vector embeddings in Qdrant."""
    
    def __init__(self):
        """Initialize vector store service."""
        self.client = None
        self.collection_name = settings.qdrant_collection
        self.embedding_dim = 384  # Will be set when collection is created
        self._connect()
    
    def _connect(self):
        """Connect to Qdrant client."""
        try:
            self.client = QdrantClient(
                host=settings.qdrant_host,
                port=settings.qdrant_port,
                api_key=settings.qdrant_api_key
            )
            logger.info(f"Connected to Qdrant at {settings.qdrant_host}:{settings.qdrant_port}")
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {str(e)}")
            raise VectorStoreError(f"Failed to connect to Qdrant: {str(e)}")
    
    def create_collection(self, embedding_dim: int = 384) -> bool:
        """
        Create a new collection in Qdrant.
        
        Args:
            embedding_dim: Dimension of the embedding vectors
            
        Returns:
            True if collection was created successfully
        """
        try:
            self.embedding_dim = embedding_dim
            
            # Check if collection already exists
            collections = self.client.get_collections()
            if any(col.name == self.collection_name for col in collections.collections):
                logger.info(f"Collection {self.collection_name} already exists")
                return True
            
            # Create collection
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=embedding_dim,
                    distance=Distance.COSINE
                )
            )
            
            logger.info(f"Created collection {self.collection_name} with dimension {embedding_dim}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create collection: {str(e)}")
            raise VectorStoreError(f"Failed to create collection: {str(e)}")
    
    def add_document_chunks(self, document_id: str, chunks: List[Dict[str, Any]]) -> bool:
        """
        Add document chunks to the vector store.
        
        Args:
            document_id: ID of the document
            chunks: List of chunk dictionaries with content and embeddings
            
        Returns:
            True if chunks were added successfully
        """
        try:
            points = []
            
            for i, chunk in enumerate(chunks):
                point_id = str(uuid.uuid4())
                
                point = PointStruct(
                    id=point_id,
                    vector=chunk['embedding'],
                    payload={
                        'document_id': document_id,
                        'chunk_id': chunk.get('id', f"chunk_{i}"),
                        'content': chunk['content'],
                        'chunk_index': i,
                        'metadata': chunk.get('metadata', {}),
                        'created_at': chunk.get('created_at')
                    }
                )
                points.append(point)
            
            # Upsert points to collection
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            logger.info(f"Added {len(points)} chunks for document {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add document chunks: {str(e)}")
            raise VectorStoreError(f"Failed to add document chunks: {str(e)}")
    
    def search_similar(self, query_embedding: List[float], 
                      top_k: int = 5, 
                      score_threshold: float = 0.0,
                      document_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Search for similar vectors.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of top results to return
            score_threshold: Minimum similarity score threshold
            document_filter: Optional document ID to filter by
            
        Returns:
            List of search results with metadata
        """
        try:
            # Build filter if document_filter is provided
            search_filter = None
            if document_filter:
                search_filter = Filter(
                    must=[
                        FieldCondition(
                            key="document_id",
                            match=MatchValue(value=document_filter)
                        )
                    ]
                )
            
            # Search for similar vectors
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                score_threshold=score_threshold,
                query_filter=search_filter
            )
            
            # Format results
            results = []
            for result in search_results:
                results.append({
                    'id': result.id,
                    'score': result.score,
                    'document_id': result.payload.get('document_id'),
                    'chunk_id': result.payload.get('chunk_id'),
                    'content': result.payload.get('content'),
                    'metadata': result.payload.get('metadata', {}),
                    'chunk_index': result.payload.get('chunk_index')
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to search similar vectors: {str(e)}")
            raise VectorStoreError(f"Failed to search similar vectors: {str(e)}")
    
    def delete_document(self, document_id: str) -> bool:
        """
        Delete all chunks for a specific document.
        
        Args:
            document_id: ID of the document to delete
            
        Returns:
            True if document was deleted successfully
        """
        try:
            # Delete points with matching document_id
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="document_id",
                            match=MatchValue(value=document_id)
                        )
                    ]
                )
            )
            
            logger.info(f"Deleted all chunks for document {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete document: {str(e)}")
            raise VectorStoreError(f"Failed to delete document: {str(e)}")
    
    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection.
        
        Returns:
            Dictionary with collection information
        """
        try:
            collection_info = self.client.get_collection(self.collection_name)
            
            return {
                'name': collection_info.config.params.vectors.size,
                'vectors_count': collection_info.vectors_count,
                'indexed_vectors_count': collection_info.indexed_vectors_count,
                'points_count': collection_info.points_count,
                'segments_count': collection_info.segments_count,
                'status': collection_info.status
            }
            
        except Exception as e:
            logger.error(f"Failed to get collection info: {str(e)}")
            return {}
    
    def health_check(self) -> bool:
        """
        Check if the vector store is healthy.
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            # Try to get collections
            self.client.get_collections()
            return True
        except Exception as e:
            logger.error(f"Vector store health check failed: {str(e)}")
            return False
