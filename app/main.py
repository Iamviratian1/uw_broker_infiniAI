"""
AI-Powered Loan Underwriting API
Optimized FastAPI application using LangChain orchestration
"""

import os
import logging
from pathlib import Path
from typing import List, Optional
import json

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import get_db, engine
from app.models import Base, Application
from app.agents.langchain_orchestrator import LangChainOrchestrator
from app.config import (
    API_TITLE, API_VERSION, API_DESCRIPTION, 
    CORS_ORIGINS, UPLOADS_DIR, DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize LangChain orchestrator
orchestrator = LangChainOrchestrator()

# Ensure uploads directory exists
UPLOADS_DIR.mkdir(exist_ok=True)


@app.post("/upload-documents")
async def upload_documents(
    files: List[UploadFile] = File(...),
    application_id: Optional[int] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload and process documents for AI-powered loan underwriting analysis.
    
    This endpoint uses LangChain orchestration for:
    - Document validation and storage
    - Text extraction from multiple formats
    - AI-powered field parsing
    - Underwriting rules evaluation
    
    Supported file types: PDF, DOCX, JPG, PNG
    """
    try:
        logger.info(f"Processing {len(files)} files for application {application_id}")
        
        # Process application using LangChain orchestrator
        # Pass the UploadFile objects directly to let the DocumentUploadAgent handle file saving
        result = await orchestrator.process_application(files, db, application_id)
        
        logger.info(f"Application processed successfully: {result.application_id}")
        return result
        
    except Exception as e:
        logger.error(f"Error processing application: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing application: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": f"{API_TITLE} is running",
        "version": API_VERSION,
        "orchestrator": "LangChain"
    }


@app.get("/applications/{application_id}")
async def get_application(application_id: int, db: Session = Depends(get_db)):
    """Get application details by ID"""
    try:
        application = db.query(Application).filter(Application.id == application_id).first()
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        return application
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving application {application_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/applications")
async def list_applications(
    skip: int = 0,
    limit: int = DEFAULT_PAGE_SIZE,
    db: Session = Depends(get_db)
):
    """List all applications with pagination"""
    try:
        # Validate pagination parameters
        if limit > MAX_PAGE_SIZE:
            limit = MAX_PAGE_SIZE
        if skip < 0:
            skip = 0
            
        applications = db.query(Application).offset(skip).limit(limit).all()
        return applications
    except Exception as e:
        logger.error(f"Error listing applications: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/application-status/{application_id}")
async def get_application_status(application_id: int, db: Session = Depends(get_db)):
    """Get the status of a specific application with detailed missing document information"""
    try:
        result = await orchestrator.get_application_status(application_id, db)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting application status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/application-details/{application_id}")
async def get_application_details(application_id: int, db: Session = Depends(get_db)):
    """Get detailed application information including missing documents and recommendations"""
    try:
        application = db.query(Application).filter(Application.id == application_id).first()
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        
        # Get missing document recommendations
        missing_docs = await orchestrator.get_missing_document_recommendations(application_id, db)
        
        # Parse confidence scores
        confidence_scores = {}
        if application.confidence_scores:
            try:
                confidence_scores = json.loads(application.confidence_scores)
            except json.JSONDecodeError:
                confidence_scores = {}
        
        return {
            "application_id": application.id,
            "status": application.application_status,
            "decision": application.decision,
            "score": application.score,
            "reason": application.reason,
            "confidence_scores": confidence_scores,
            "created_at": application.created_at.isoformat() if application.created_at else None,
            "updated_at": application.updated_at.isoformat() if application.updated_at else None,
            "missing_documents": missing_docs,
            "can_upload_more": application.application_status in ["pending", "incomplete", "missing_documents"],
            "application_data": {
                "full_name": application.full_name,
                "income": application.income,
                "credit_score": application.credit_score,
                "loan_amount": application.loan_amount,
                "employment_status": application.employment_status,
                "job_title": application.job_title,
                "employer_name": application.employer_name,
                "age": application.age,
                "visa_status": application.visa_status,
                "marital_status": application.marital_status,
                "monthly_expenses": application.monthly_expenses,
                "down_payment": application.down_payment,
                "property_value": application.property_value,
                "number_of_dependents": application.number_of_dependents,
                "existing_loans": application.existing_loans,
                "gds_ratio": application.gds_ratio,
                "tds_ratio": application.tds_ratio,
                "stress_test_passed": application.stress_test_passed,
                "employment_stability_score": application.employment_stability_score,
                "credit_history_score": application.credit_history_score
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting application details: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/dashboard/stats")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    try:
        total_applications = db.query(Application).count()
        pending_applications = db.query(Application).filter(
            Application.application_status == "pending"
        ).count()
        approved_applications = db.query(Application).filter(
            Application.decision == "approve"
        ).count()
        rejected_applications = db.query(Application).filter(
            Application.decision == "reject"
        ).count()
        
        return {
            "total_applications": total_applications,
            "pending_applications": pending_applications,
            "approved_applications": approved_applications,
            "rejected_applications": rejected_applications
        }
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": API_TITLE,
        "version": API_VERSION,
        "orchestrator": "LangChain",
        "endpoints": {
            "upload_documents": "/upload-documents",
            "health": "/health",
            "applications": "/applications",
            "application_by_id": "/applications/{id}",
            "application_status": "/application-status/{id}",
            "dashboard_stats": "/dashboard/stats",
            "docs": "/docs"
        }
    } 