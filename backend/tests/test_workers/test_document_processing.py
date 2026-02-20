"""
Tests for document processing background tasks.
"""

import pytest
import tempfile
import os
from unittest.mock import patch, MagicMock, call
from celery.exceptions import Retry

from app.workers.document_processing import (
    process_document_task,
    delete_document_task,
    reprocess_document_task
)


class TestDocumentProcessingTasks:
    """Test cases for document processing tasks."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.document_id = "test-doc-123"
        self.file_path = "/tmp/test_document.pdf"
    
    @patch('app.workers.document_processing.DocumentProcessor')
    @patch('app.workers.document_processing.RAGService')
    @patch('app.workers.document_processing.SessionLocal')
    def test_process_document_task_success(self, mock_session, mock_rag, mock_processor):
        """Test successful document processing."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_document = MagicMock()
        mock_document.id = self.document_id
        mock_document.content = ""
        mock_document.status = "processing"
        mock_document.document_metadata = {}
        mock_db.query.return_value.filter.return_value.first.return_value = mock_document
        
        # Mock document processor
        mock_processor_instance = mock_processor.return_value
        mock_processor_instance.process_document.return_value = {
            'content': 'Test document content',
            'chunks': [
                {'id': 'chunk_1', 'content': 'Chunk 1', 'metadata': {}},
                {'id': 'chunk_2', 'content': 'Chunk 2', 'metadata': {}}
            ],
            'metadata': {'chunk_count': 2, 'total_characters': 100}
        }
        mock_processor_instance.create_document_chunks.return_value = [
            MagicMock(), MagicMock()
        ]
        
        # Mock RAG service
        mock_rag_instance = mock_rag.return_value
        mock_rag_instance.process_document.return_value = True
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
            tmp_file.write(b"test pdf content")
            file_path = tmp_file.name
        
        try:
            # Mock current task
            with patch('app.workers.document_processing.current_task') as mock_task:
                mock_task.update_state = MagicMock()
                
                result = process_document_task(self.document_id, file_path)
                
                assert result['status'] == 'completed'
                assert result['document_id'] == self.document_id
                assert result['chunks_created'] == 2
                assert result['content_length'] == 100
                
                # Verify database updates
                assert mock_document.content == 'Test document content'
                assert mock_document.status == 'completed'
                mock_db.commit.assert_called()
                
                # Verify RAG processing
                mock_rag_instance.process_document.assert_called_once()
                
        finally:
            os.unlink(file_path)
    
    @patch('app.workers.document_processing.DocumentProcessor')
    @patch('app.workers.document_processing.SessionLocal')
    def test_process_document_task_document_not_found(self, mock_session, mock_processor):
        """Test document processing when document not found."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
            tmp_file.write(b"test pdf content")
            file_path = tmp_file.name
        
        try:
            with patch('app.workers.document_processing.current_task') as mock_task:
                mock_task.update_state = MagicMock()
                
                with pytest.raises(Exception, match="Document test-doc-123 not found"):
                    process_document_task(self.document_id, file_path)
                
        finally:
            os.unlink(file_path)
    
    @patch('app.workers.document_processing.DocumentProcessor')
    @patch('app.workers.document_processing.SessionLocal')
    def test_process_document_task_processing_error(self, mock_session, mock_processor):
        """Test document processing error handling."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_document = MagicMock()
        mock_document.id = self.document_id
        mock_document.status = "processing"
        mock_document.document_metadata = {}
        mock_db.query.return_value.filter.return_value.first.return_value = mock_document
        
        # Mock document processor to raise exception
        mock_processor_instance = mock_processor.return_value
        mock_processor_instance.process_document.side_effect = Exception("Processing error")
        
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
            tmp_file.write(b"test pdf content")
            file_path = tmp_file.name
        
        try:
            with patch('app.workers.document_processing.current_task') as mock_task:
                mock_task.update_state = MagicMock()
                
                with pytest.raises(Exception):
                    process_document_task(self.document_id, file_path)
                
                # Verify document status was updated to failed
                assert mock_document.status == 'failed'
                assert 'error' in mock_document.document_metadata
                mock_db.commit.assert_called()
                
        finally:
            os.unlink(file_path)
    
    @patch('app.workers.document_processing.RAGService')
    @patch('app.workers.document_processing.SessionLocal')
    def test_delete_document_task_success(self, mock_session, mock_rag):
        """Test successful document deletion."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_document = MagicMock()
        mock_document.id = self.document_id
        mock_document.file_path = self.file_path
        mock_db.query.return_value.filter.return_value.first.return_value = mock_document
        
        # Mock RAG service
        mock_rag_instance = mock_rag.return_value
        mock_rag_instance.delete_document.return_value = True
        
        # Mock file system
        with patch('os.path.exists', return_value=True), \
             patch('os.remove') as mock_remove:
            
            with patch('app.workers.document_processing.current_task') as mock_task:
                mock_task.update_state = MagicMock()
                
                result = delete_document_task(self.document_id)
                
                assert result['status'] == 'completed'
                assert result['document_id'] == self.document_id
                assert result['message'] == 'Document deleted successfully'
                
                # Verify RAG deletion
                mock_rag_instance.delete_document.assert_called_once_with(self.document_id)
                
                # Verify file deletion
                mock_remove.assert_called_once_with(self.file_path)
                
                # Verify database deletion
                mock_db.delete.assert_called_once_with(mock_document)
                mock_db.commit.assert_called()
    
    @patch('app.workers.document_processing.RAGService')
    @patch('app.workers.document_processing.SessionLocal')
    def test_delete_document_task_document_not_found(self, mock_session, mock_rag):
        """Test document deletion when document not found."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        with patch('app.workers.document_processing.current_task') as mock_task:
            mock_task.update_state = MagicMock()
            
            with pytest.raises(Exception, match="Document test-doc-123 not found"):
                delete_document_task(self.document_id)
    
    @patch('app.workers.document_processing.RAGService')
    @patch('app.workers.document_processing.SessionLocal')
    def test_delete_document_task_error(self, mock_session, mock_rag):
        """Test document deletion error handling."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_document = MagicMock()
        mock_document.id = self.document_id
        mock_document.file_path = self.file_path
        mock_db.query.return_value.filter.return_value.first.return_value = mock_document
        
        # Mock RAG service to raise exception
        mock_rag_instance = mock_rag.return_value
        mock_rag_instance.delete_document.side_effect = Exception("RAG deletion error")
        
        with patch('app.workers.document_processing.current_task') as mock_task:
            mock_task.update_state = MagicMock()
            
            with pytest.raises(Exception):
                delete_document_task(self.document_id)
    
    @patch('app.workers.document_processing.process_document_task')
    @patch('app.workers.document_processing.RAGService')
    @patch('app.workers.document_processing.SessionLocal')
    def test_reprocess_document_task_success(self, mock_session, mock_rag, mock_process_task):
        """Test successful document reprocessing."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_document = MagicMock()
        mock_document.id = self.document_id
        mock_document.file_path = self.file_path
        mock_db.query.return_value.filter.return_value.first.return_value = mock_document
        
        # Mock RAG service
        mock_rag_instance = mock_rag.return_value
        mock_rag_instance.delete_document.return_value = True
        
        # Mock process_document_task
        mock_process_task.delay.return_value.get.return_value = {
            'status': 'completed',
            'document_id': self.document_id
        }
        
        with patch('app.workers.document_processing.current_task') as mock_task:
            mock_task.update_state = MagicMock()
            
            result = reprocess_document_task(self.document_id)
            
            assert result['status'] == 'completed'
            assert result['document_id'] == self.document_id
            
            # Verify RAG deletion
            mock_rag_instance.delete_document.assert_called_once_with(self.document_id)
            
            # Verify reprocessing
            mock_process_task.delay.assert_called_once_with(self.document_id, self.file_path)
    
    @patch('app.workers.document_processing.RAGService')
    @patch('app.workers.document_processing.SessionLocal')
    def test_reprocess_document_task_document_not_found(self, mock_session, mock_rag):
        """Test document reprocessing when document not found."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        with patch('app.workers.document_processing.current_task') as mock_task:
            mock_task.update_state = MagicMock()
            
            with pytest.raises(Exception, match="Document test-doc-123 not found"):
                reprocess_document_task(self.document_id)
    
    @patch('app.workers.document_processing.RAGService')
    @patch('app.workers.document_processing.SessionLocal')
    def test_reprocess_document_task_error(self, mock_session, mock_rag):
        """Test document reprocessing error handling."""
        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        mock_document = MagicMock()
        mock_document.id = self.document_id
        mock_document.file_path = self.file_path
        mock_db.query.return_value.filter.return_value.first.return_value = mock_document
        
        # Mock RAG service to raise exception
        mock_rag_instance = mock_rag.return_value
        mock_rag_instance.delete_document.side_effect = Exception("RAG deletion error")
        
        with patch('app.workers.document_processing.current_task') as mock_task:
            mock_task.update_state = MagicMock()
            
            with pytest.raises(Exception):
                reprocess_document_task(self.document_id)










