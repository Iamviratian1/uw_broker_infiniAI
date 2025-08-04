"""
Text Extractor Agent for AI-Powered Loan Underwriting System
Extracts text from various document formats using OCR and parsing libraries
"""

import os
import fitz  # PyMuPDF
import pdfplumber
from docx import Document
import pytesseract
from PIL import Image
import cv2
from typing import List, Dict, Any

from langchain.tools import BaseTool
from pydantic import Field


class TextExtractorAgent(BaseTool):
    """Agent responsible for extracting text from various file formats"""
    
    name = "text_extractor_agent"
    description = "Extracts text from PDF, DOCX, and image files using OCR and parsing"
    extracted_text: str = Field(default="", description="Combined extracted text")
    processed_files: List[str] = Field(default_factory=list, description="List of processed files")
    
    def __init__(self):
        super().__init__()
        self.extracted_text = ""
        self.processed_files = []
    
    def _run(self, file_paths: List[str]) -> Dict[str, Any]:
        """
        Extract text from multiple files and combine into a single string
        
        Args:
            file_paths: List of file paths to process
            
        Returns:
            Dictionary with extracted text and metadata
        """
        combined_text = ""
        processed_files = []
        
        for file_path in file_paths:
            if not os.path.exists(file_path):
                continue
                
            file_extension = os.path.splitext(file_path)[1].lower()
            filename = os.path.basename(file_path)
            
            try:
                if file_extension == '.pdf':
                    text = self._extract_pdf_text(file_path)
                elif file_extension == '.docx':
                    text = self._extract_docx_text(file_path)
                elif file_extension in ['.jpg', '.jpeg', '.png']:
                    text = self._extract_image_text(file_path)
                else:
                    text = ""
                    print(f"Unsupported file type: {file_extension}")
                
                combined_text += f"\n--- {filename} ---\n{text}\n"
                processed_files.append(filename)
                
            except Exception as e:
                print(f"Error processing {filename}: {e}")
                # Continue with other files even if one fails
        
        self.extracted_text = combined_text
        self.processed_files = processed_files
        
        return {
            "status": "success",
            "extracted_text": combined_text,
            "processed_files": processed_files,
            "text_length": len(combined_text)
        }
    
    def extract_text_from_files(self, file_paths: List[str]) -> str:
        """Legacy method for backward compatibility"""
        result = self._run(file_paths)
        return result["extracted_text"]
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF using PyMuPDF and pdfplumber"""
        text_content = ""
        
        # Try PyMuPDF first
        try:
            doc = fitz.open(file_path)
            for page in doc:
                text_content += page.get_text()
            doc.close()
        except Exception as e:
            print(f"PyMuPDF failed: {e}")
            # Fallback to pdfplumber
            try:
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        text_content += page.extract_text() or ""
            except Exception as e2:
                raise Exception(f"Failed to parse PDF: {e2}")
        
        return text_content
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text_content = ""
            
            # Extract from paragraphs
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            
            # Extract from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text_content += cell.text + " "
            
            return text_content
        except Exception as e:
            raise Exception(f"Failed to parse DOCX: {e}")
    
    def _extract_image_text(self, file_path: str) -> str:
        """Extract text from images using OCR"""
        try:
            # Read image
            image = cv2.imread(file_path)
            if image is None:
                raise Exception("Could not read image file")
            
            # Preprocess image for better OCR
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply thresholding to get better text recognition
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Convert to PIL Image for pytesseract
            pil_image = Image.fromarray(thresh)
            
            # Extract text using OCR
            text = pytesseract.image_to_string(pil_image)
            
            return text
        except Exception as e:
            raise Exception(f"Failed to extract text from image: {e}")
    
    def get_processed_files(self) -> List[str]:
        """Get list of successfully processed files"""
        return self.processed_files 