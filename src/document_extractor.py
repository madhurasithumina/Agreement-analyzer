"""
Document Extraction Module
Extracts text from uploaded PDF and image files
"""

import os
import logging
from pathlib import Path

# PDF extraction
import PyPDF2
import pdfplumber

# Image extraction (OCR)
from PIL import Image
import pytesseract

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentExtractor:
    """
    Extracts text from PDF and image documents.
    Supports multiple formats: PDF, PNG, JPG, JPEG
    """
    
    def __init__(self, tesseract_path=None):
        """
        Initialize DocumentExtractor.
        
        Args:
            tesseract_path (str): Path to Tesseract executable (for OCR)
        """
        self.supported_formats = ['.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp']
        
        # Set Tesseract path if provided (required on Windows)
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
    
    def extract_text(self, file_path):
        """
        Extract text from document based on file type.
        
        Args:
            file_path (str): Path to the document file
            
        Returns:
            str: Extracted text content
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        try:
            if file_ext == '.pdf':
                return self.extract_from_pdf(file_path)
            else:
                return self.extract_from_image(file_path)
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            raise
    
    def extract_from_pdf(self, pdf_path):
        """
        Extract text from PDF file using pdfplumber (better for tables and complex layouts).
        Falls back to PyPDF2 if pdfplumber fails.
        
        Args:
            pdf_path (str): Path to PDF file
            
        Returns:
            str: Extracted text
        """
        logger.info(f"Extracting text from PDF: {pdf_path}")
        text = ""
        
        try:
            # Try pdfplumber first (better extraction)
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                    logger.info(f"Extracted page {page_num}/{len(pdf.pages)}")
            
            if not text.strip():
                logger.warning("pdfplumber extracted empty text, trying PyPDF2...")
                raise ValueError("Empty text from pdfplumber")
                
        except Exception as e:
            logger.warning(f"pdfplumber failed: {str(e)}, falling back to PyPDF2")
            
            # Fallback to PyPDF2
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        text += page.extract_text() + "\n\n"
                        logger.info(f"Extracted page {page_num + 1}/{len(pdf_reader.pages)}")
            except Exception as e2:
                logger.error(f"PyPDF2 also failed: {str(e2)}")
                raise
        
        logger.info(f"Successfully extracted {len(text)} characters from PDF")
        return text.strip()
    
    def extract_from_image(self, image_path):
        """
        Extract text from image using OCR (Tesseract).
        
        Args:
            image_path (str): Path to image file
            
        Returns:
            str: Extracted text
        """
        logger.info(f"Extracting text from image: {image_path}")
        
        try:
            # Open image
            image = Image.open(image_path)
            
            # Preprocess image for better OCR
            # Convert to grayscale
            if image.mode != 'L':
                image = image.convert('L')
            
            # Perform OCR
            text = pytesseract.image_to_string(image, lang='eng')
            
            logger.info(f"Successfully extracted {len(text)} characters from image")
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
            raise
    
    def extract_and_save(self, file_path, output_path):
        """
        Extract text and save to a text file.
        
        Args:
            file_path (str): Path to input document
            output_path (str): Path to save extracted text
        """
        text = self.extract_text(file_path)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        logger.info(f"Extracted text saved to: {output_path}")
        return text


if __name__ == "__main__":
    # Example usage
    extractor = DocumentExtractor()
    
    # For Windows, you might need to set Tesseract path:
    # extractor = DocumentExtractor(tesseract_path=r'C:\Program Files\Tesseract-OCR\tesseract.exe')
    
    # Test with a sample file
    test_file = "../uploads/sample_contract.pdf"
    if os.path.exists(test_file):
        text = extractor.extract_text(test_file)
        print(f"Extracted {len(text)} characters")
        print(f"\nFirst 500 characters:\n{text[:500]}")
