import os
from typing import Tuple, List
import pdfplumber
from docx import Document
from PIL import Image
import pytesseract
from utils.text_utils import chunk_text, clean_text
from utils.logger import logger
from config import settings

class DocumentProcessor:
    """Process various document types and extract text"""
    
    def __init__(self):
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
    
    def process_document(self, file_path: str, file_type: str) -> Tuple[str, List[str]]:
        """
        Process a document and return full text and chunks
        
        Args:
            file_path: Path to the document
            file_type: Type of document (.pdf, .docx, etc.)
        
        Returns:
            Tuple of (full_text, list_of_chunks)
        """
        logger.info(f"Processing document: {file_path} (type: {file_type})")
        
        try:
            if file_type == '.pdf':
                text = self._extract_pdf(file_path)
            elif file_type in ['.docx', '.doc']:
                text = self._extract_docx(file_path)
            elif file_type == '.txt':
                text = self._extract_txt(file_path)
            elif file_type in ['.png', '.jpg', '.jpeg']:
                text = self._extract_image_ocr(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            # Clean the extracted text
            text = clean_text(text)
            
            # Create chunks
            chunks = chunk_text(text, self.chunk_size, self.chunk_overlap)
            
            logger.info(f"Extracted {len(text)} characters, created {len(chunks)} chunks")
            return text, chunks
        
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {str(e)}")
            raise
    
    def _extract_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.error(f"Error extracting PDF: {str(e)}")
            raise
        return text
    
    def _extract_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            logger.error(f"Error extracting DOCX: {str(e)}")
            raise
        return text
    
    def _extract_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
    
    def _extract_image_ocr(self, file_path: str) -> str:
        """Extract text from image using OCR"""
        try:
            image = Image.open(file_path)
            # Use Tesseract with multiple language support including Hindi
            text = pytesseract.image_to_string(
                image,
                lang='eng+hin'  # English and Hindi, add more as needed
            )
            return text
        except Exception as e:
            logger.error(f"Error in OCR: {str(e)}")
            raise

# Global instance
document_processor = DocumentProcessor()
