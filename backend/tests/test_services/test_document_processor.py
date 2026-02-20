"""
Tests for document processing service.
"""

import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, mock_open

from app.services.document_processor import DocumentProcessor
from app.core.exceptions import DocumentProcessingError, UnsupportedFileTypeError


class TestDocumentProcessor:
    """Test cases for DocumentProcessor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.processor = DocumentProcessor(chunk_size=100, chunk_overlap=20)
    
    def test_init(self):
        """Test DocumentProcessor initialization."""
        assert self.processor.chunk_size == 100
        assert self.processor.chunk_overlap == 20
        assert len(self.processor.supported_types) == 4
        assert 'pdf' in self.processor.supported_types
        assert 'docx' in self.processor.supported_types
        assert 'md' in self.processor.supported_types
        assert 'txt' in self.processor.supported_types
    
    def test_process_document_unsupported_type(self):
        """Test processing unsupported file type."""
        with tempfile.NamedTemporaryFile(suffix='.xyz', delete=False) as tmp_file:
            tmp_file.write(b"test content")
            tmp_path = tmp_file.name
        
        try:
            with pytest.raises(DocumentProcessingError):
                self.processor.process_document(tmp_path, "test-doc-id")
        finally:
            os.unlink(tmp_path)
    
    def test_process_text_file(self):
        """Test processing text file."""
        content = "This is a test document.\nIt has multiple lines.\nFor testing purposes."
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp_file:
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            result = self.processor.process_document(tmp_path, "test-doc-id")
            
            assert result['content'] == content
            assert len(result['chunks']) > 0
            assert result['metadata']['file_extension'] == 'txt'
            assert result['metadata']['line_count'] == 3
            assert result['metadata']['word_count'] == 12
        finally:
            os.unlink(tmp_path)
    
    def test_process_markdown_file(self):
        """Test processing markdown file."""
        content = "# Test Document\n\nThis is a **test** document with *markdown* formatting."
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as tmp_file:
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            result = self.processor.process_document(tmp_path, "test-doc-id")
            
            assert "Test Document" in result['content']
            assert "test" in result['content']
            assert len(result['chunks']) > 0
            assert result['metadata']['file_extension'] == 'md'
        finally:
            os.unlink(tmp_path)
    
    def test_chunk_text(self):
        """Test text chunking functionality."""
        text = "This is a test document. " * 10  # 250 characters
        chunks = self.processor._chunk_text(text)
        
        assert len(chunks) > 0
        for chunk in chunks:
            assert 'id' in chunk
            assert 'content' in chunk
            assert 'start_pos' in chunk
            assert 'end_pos' in chunk
            assert 'length' in chunk
            assert len(chunk['content']) <= self.processor.chunk_size
    
    def test_chunk_text_empty(self):
        """Test chunking empty text."""
        chunks = self.processor._chunk_text("")
        assert chunks == []
    
    def test_chunk_text_single_word(self):
        """Test chunking single word."""
        chunks = self.processor._chunk_text("test")
        assert len(chunks) >= 1
        assert chunks[0]['content'] == "test"
    
    def test_create_document_chunks(self):
        """Test creating DocumentChunk objects."""
        chunks_data = [
            {
                'id': 'chunk_0',
                'content': 'Test content 1',
                'start_pos': 0,
                'end_pos': 13,
                'length': 13
            },
            {
                'id': 'chunk_1',
                'content': 'Test content 2',
                'start_pos': 14,
                'end_pos': 27,
                'length': 13
            }
        ]
        
        document_chunks = self.processor.create_document_chunks("test-doc-id", chunks_data)
        
        assert len(document_chunks) == 2
        assert document_chunks[0].document_id == "test-doc-id"
        assert document_chunks[0].content == "Test content 1"
        assert document_chunks[0].chunk_index == "chunk_0"
        assert document_chunks[1].content == "Test content 2"
    
    @patch('app.services.document_processor.PyPDF2.PdfReader')
    def test_process_pdf(self, mock_pdf_reader):
        """Test PDF processing with mocked PyPDF2."""
        # Mock PDF reader
        mock_page = type('MockPage', (), {
            'extract_text': lambda self: "PDF content here"
        })()
        mock_reader = type('MockReader', (), {
            'pages': [mock_page, mock_page]
        })()
        mock_pdf_reader.return_value = mock_reader
        
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
            tmp_file.write(b"fake pdf content")
            tmp_path = tmp_file.name
        
        try:
            content, metadata = self.processor._process_pdf(tmp_path)
            
            assert "PDF content here" in content
            assert metadata['page_count'] == 2
        finally:
            os.unlink(tmp_path)
    
    @patch('app.services.document_processor.docx.Document')
    def test_process_docx(self, mock_docx):
        """Test DOCX processing with mocked python-docx."""
        # Mock DOCX document
        mock_para1 = type('MockPara', (), {'text': 'First paragraph'})()
        mock_para2 = type('MockPara', (), {'text': 'Second paragraph'})()
        mock_doc = type('MockDoc', (), {
            'paragraphs': [mock_para1, mock_para2]
        })()
        mock_docx.return_value = mock_doc
        
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp_file:
            tmp_file.write(b"fake docx content")
            tmp_path = tmp_file.name
        
        try:
            content, metadata = self.processor._process_docx(tmp_path)
            
            assert "First paragraph" in content
            assert "Second paragraph" in content
            assert metadata['paragraph_count'] == 2
        finally:
            os.unlink(tmp_path)
    
    def test_process_document_error_handling(self):
        """Test error handling in document processing."""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp_file:
            tmp_file.write(b"test content")
            tmp_path = tmp_file.name
        
        try:
            # Mock file reading to raise an exception
            with patch('builtins.open', side_effect=IOError("File read error")):
                with pytest.raises(DocumentProcessingError):
                    self.processor.process_document(tmp_path, "test-doc-id")
        finally:
            os.unlink(tmp_path)
