"""
Document Upload Agent for AI-Powered Loan Underwriting System
Handles file validation, secure storage, and cleanup operations
"""

import os
import shutil
import uuid
from typing import List, Dict, Any
from pathlib import Path
from fastapi import UploadFile, HTTPException

from langchain.tools import BaseTool
from pydantic import Field


class DocumentUploadAgent(BaseTool):
    """Agent responsible for handling document uploads and file management"""
    
    name = "document_upload_agent"
    description = "Handles document uploads, validation, and file management"
    upload_dir: str = Field(default="uploads", description="Directory to store uploaded files")
    
    def __init__(self, upload_dir: str = "uploads"):
        super().__init__()
        self.upload_dir = upload_dir
        self._ensure_upload_directory()
    
    def _ensure_upload_directory(self):
        """Ensure the upload directory exists"""
        os.makedirs(self.upload_dir, exist_ok=True)
    
    def _run(self, files: List[UploadFile]) -> Dict[str, Any]:
        """
        Process multiple uploaded files and save them to the uploads directory
        
        Args:
            files: List of uploaded files
            
        Returns:
            Dictionary with file paths and validation results
        """
        print(f"DocumentUploadAgent._run called with files type: {type(files)}")
        print(f"Files length: {len(files)}")
        if files:
            print(f"First file type: {type(files[0])}")
            print(f"First file: {files[0]}")
        
        if not files:
            raise HTTPException(
                status_code=400,
                detail="No files uploaded. Please upload at least one file."
            )
        
        # Validate file types
        allowed_extensions = ['.pdf', '.docx', '.jpg', '.jpeg', '.png']
        file_paths = []
        processed_files = []
        
        for file in files:
            file_extension = os.path.splitext(file.filename)[1].lower()
            
            if file_extension not in allowed_extensions:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type: {file_extension}. Allowed types: {', '.join(allowed_extensions)}"
                )
            
            # Generate unique filename to avoid conflicts
            unique_filename = f"{uuid.uuid4()}_{file.filename}"
            file_path = os.path.join(self.upload_dir, unique_filename)
            
            try:
                # Save the uploaded file
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
                
                # Reset file position for potential future reads
                file.file.seek(0)
                
                file_paths.append(file_path)
                processed_files.append(file.filename)
                
            except Exception as e:
                # Clean up any files that were already saved
                for saved_path in file_paths:
                    if os.path.exists(saved_path):
                        os.remove(saved_path)
                raise HTTPException(
                    status_code=500,
                    detail=f"Error saving file {file.filename}: {str(e)}"
                )
        
        return {
            "status": "success",
            "file_paths": file_paths,
            "processed_files": processed_files,
            "count": len(file_paths)
        }
    
    def process_uploads(self, files: List[UploadFile]) -> List[str]:
        """Legacy method for backward compatibility"""
        result = self._run(files)
        return result["file_paths"]
    
    def cleanup_files(self, file_paths: List[str]):
        """Clean up uploaded files after processing"""
        for file_path in file_paths:
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    print(f"Warning: Could not delete file {file_path}: {e}") 