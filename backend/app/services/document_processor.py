"""
Document processing service for HelpDeskPro RAG system.
"""

import os
import uuid
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

# Document processing libraries
import PyPDF2
import docx
import markdown
from bs4 import BeautifulSoup

from app.models.database import Document, DocumentChunk
from app.core.exceptions import DocumentProcessingError, UnsupportedFileTypeError

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Service for processing and chunking documents."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize document processor.
        
        Args:
            chunk_size: Size of each text chunk in characters
            chunk_overlap: Overlap between chunks in characters
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.supported_types = {
            'pdf': self._process_pdf,
            'docx': self._process_docx,
            'md': self._process_markdown,
            'txt': self._process_text
        }
    
    def process_document(self, file_path: str, document_id: str) -> Dict[str, Any]:
        """
        Process a document and extract content.
        
        Args:
            file_path: Path to the document file
            document_id: ID of the document
            
        Returns:
            Dictionary containing extracted content and metadata
            
        Raises:
            DocumentProcessingError: If document processing fails
            UnsupportedFileTypeError: If file type is not supported
        """
        try:
            file_extension = Path(file_path).suffix.lower().lstrip('.')
            
            if file_extension not in self.supported_types:
                raise UnsupportedFileTypeError(file_extension)
            
            # Extract content using appropriate processor
            processor = self.supported_types[file_extension]
            content, metadata = processor(file_path)
            
            # Chunk the content
            chunks = self._chunk_text(content)
            
            return {
                'content': content,
                'chunks': chunks,
                'metadata': {
                    **metadata,
                    'chunk_count': len(chunks),
                    'total_characters': len(content),
                    'file_extension': file_extension
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing document {document_id}: {str(e)}")
            raise DocumentProcessingError(f"Failed to process document: {str(e)}")
    
    def _process_pdf(self, file_path: str) -> tuple[str, Dict[str, Any]]:
        """Process PDF document."""
        try:
            content = ""
            metadata = {}
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                metadata['page_count'] = len(pdf_reader.pages)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    content += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            return content.strip(), metadata
            
        except Exception as e:
            raise DocumentProcessingError(f"Failed to process PDF: {str(e)}")
    
    def _process_docx(self, file_path: str) -> tuple[str, Dict[str, Any]]:
        """Process DOCX document."""
        try:
            doc = docx.Document(file_path)
            content = ""
            metadata = {'paragraph_count': 0}
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content += paragraph.text + "\n"
                    metadata['paragraph_count'] += 1
            
            return content.strip(), metadata
            
        except Exception as e:
            raise DocumentProcessingError(f"Failed to process DOCX: {str(e)}")
    
    def _process_markdown(self, file_path: str) -> tuple[str, Dict[str, Any]]:
        """Process Markdown document."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Convert markdown to HTML and extract text
            html = markdown.markdown(content)
            soup = BeautifulSoup(html, 'html.parser')
            text_content = soup.get_text()
            
            metadata = {
                'original_markdown': content,
                'html_length': len(html)
            }
            
            return text_content.strip(), metadata
            
        except Exception as e:
            raise DocumentProcessingError(f"Failed to process Markdown: {str(e)}")
    
    def _process_text(self, file_path: str) -> tuple[str, Dict[str, Any]]:
        """Process plain text document."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            metadata = {
                'line_count': len(content.splitlines()),
                'word_count': len(content.split())
            }
            
            return content.strip(), metadata
            
        except Exception as e:
            raise DocumentProcessingError(f"Failed to process text file: {str(e)}")
    
    def _chunk_text(self, text: str) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            
        Returns:
            List of chunk dictionaries
        """
        if not text:
            return []
        
        chunks = []
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                search_start = max(start, end - 100)
                sentence_end = text.rfind('.', search_start, end)
                if sentence_end > start:
                    end = sentence_end + 1
            
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunks.append({
                    'id': f"chunk_{chunk_id}",
                    'content': chunk_text,
                    'start_pos': start,
                    'end_pos': end,
                    'length': len(chunk_text)
                })
                chunk_id += 1
            
            # Move start position with overlap
            start = max(start + 1, end - self.chunk_overlap)
        
        return chunks
    
    def create_document_chunks(self, document_id: str, chunks: List[Dict[str, Any]]) -> List[DocumentChunk]:
        """
        Create DocumentChunk objects from chunk data.
        
        Args:
            document_id: ID of the parent document
            chunks: List of chunk dictionaries
            
        Returns:
            List of DocumentChunk objects
        """
        document_chunks = []
        
        for chunk_data in chunks:
            chunk = DocumentChunk(
                document_id=document_id,
                content=chunk_data['content'],
                chunk_index=chunk_data['id'],
                metadata={
                    'start_pos': chunk_data['start_pos'],
                    'end_pos': chunk_data['end_pos'],
                    'length': chunk_data['length']
                }
            )
            document_chunks.append(chunk)
        
        return document_chunks










