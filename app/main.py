import os
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import json

from .database import get_db, engine
from .models import Base, Application
from .agents.workflow_orchestrator import WorkflowOrchestrator

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-Powered Loan Underwriting API",
    description="Modular agent-based loan underwriting system with OpenAI GPT integration",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Initialize workflow orchestrator
orchestrator = WorkflowOrchestrator()

@app.post("/upload-documents")
async def upload_documents(
    files: List[UploadFile] = File(...),
    application_id: int = Form(None),  # Optional application ID for returning users (from FormData)
    db: Session = Depends(get_db)
):
    """
    Upload multiple documents for AI-powered loan underwriting analysis.
    
    This endpoint processes uploaded documents through a complete workflow:
    1. Document upload and validation
    2. Text extraction from various file formats
    3. AI-powered parsing using OpenAI GPT
    4. Underwriting rules evaluation
    5. Database storage and response generation
    
    Supported file types: PDF, DOCX, JPG, PNG
    
    For returning users, provide user_id to link to previous applications.
    """
    
    try:
        # Process the complete workflow
        result = await orchestrator.process_application(files, db, application_id)
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing application: {str(e)}"
        )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "message": "AI-Powered Loan Underwriting API is running",
        "version": "1.0.0"
    }

@app.get("/applications/{application_id}")
async def get_application(application_id: int, db: Session = Depends(get_db)):
    """Get application details by ID"""
    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    return application

@app.get("/applications")
async def list_applications(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """List all applications with pagination"""
    applications = db.query(Application).offset(skip).limit(limit).all()
    return applications

@app.get("/application-status/{application_id}")
async def get_application_status(application_id: int, db: Session = Depends(get_db)):
    """Get the status of a specific application"""
    application = db.query(Application).filter(Application.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    return {
        "application_id": application_id,
        "application": {
            "id": application.id,
            "status": application.application_status,
            "decision": application.decision,
            "score": application.score,
            "reason": application.reason,
            "created_at": application.created_at,
            "updated_at": application.updated_at
        }
    }

@app.get("/continue-application/{application_id}")
async def continue_application(application_id: int, db: Session = Depends(get_db)):
    """Get information about what documents are still needed for a specific application"""
    application = db.query(Application).filter(
        Application.id == application_id,
        Application.decision == "missing_documents"
    ).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found or not incomplete")
    
    return {
        "application_id": application_id,
        "current_status": application.application_status,
        "missing_documents": application.reason,  # Contains the missing documents list
        "last_updated": application.updated_at,
        "message": "Please upload the missing documents to continue your application"
    }

@app.get("/dashboard/stats")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics from the database"""
    try:
        # Get total applications
        total_applications = db.query(Application).count()
        
        # Get applications by status
        pending_applications = db.query(Application).filter(
            Application.application_status == "pending"
        ).count()
        
        completed_applications = db.query(Application).filter(
            Application.application_status.in_(["approved", "rejected", "conditional_approve", "rework"])
        ).count()
        
        approved_applications = db.query(Application).filter(
            Application.application_status == "approved"
        ).count()
        
        rejected_applications = db.query(Application).filter(
            Application.application_status == "rejected"
        ).count()
        
        return {
            "total": total_applications,
            "pending": pending_applications,
            "completed": completed_applications,
            "approved": approved_applications,
            "rejected": rejected_applications
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard stats: {str(e)}")

@app.get("/dashboard/applications")
async def get_dashboard_applications(db: Session = Depends(get_db), limit: int = 10):
    """Get recent applications for dashboard"""
    try:
        applications = db.query(Application).order_by(
            Application.created_at.desc()
        ).limit(limit).all()
        
        return [
            {
                "id": app.id,
                "full_name": app.full_name,
                "loan_amount": app.loan_amount,
                "loan_type": app.loan_type,
                "application_status": app.application_status,
                "created_at": app.created_at.isoformat() if app.created_at else None
            }
            for app in applications
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching applications: {str(e)}")

@app.get("/dashboard/analysis/{application_id}")
async def get_application_analysis(application_id: int, db: Session = Depends(get_db)):
    """Get detailed analysis for a specific application"""
    try:
        application = db.query(Application).filter(Application.id == application_id).first()
        
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        
        # Use stored underwriting metrics from database
        gds_ratio = application.gds_ratio
        tds_ratio = application.tds_ratio
        stress_test_passed = application.stress_test_passed
        employment_stability_score = application.employment_stability_score
        credit_history_score = application.credit_history_score
        
        # Parse confidence scores
        confidence_scores = {}
        if application.confidence_scores:
            try:
                confidence_scores = json.loads(application.confidence_scores)
            except:
                confidence_scores = {}
        
        # Calculate overall confidence
        if confidence_scores:
            confident_fields = sum(1 for score in confidence_scores.values() if score)
            total_fields = len(confidence_scores)
            overall_confidence = (confident_fields / total_fields) * 100 if total_fields > 0 else 0
        else:
            overall_confidence = 0
        
        return {
            "application_id": application.id,
            "full_name": application.full_name,
            "submission_date": application.created_at.strftime("%B %d, %Y") if application.created_at else "Unknown",
            "status": application.application_status or "pending",
            "decision": application.decision or "pending",
            "financial_assessment": {
                "income": application.income,
                "credit_score": application.credit_score,
                "gds_ratio": round(gds_ratio, 1) if gds_ratio else None,
                "tds_ratio": round(tds_ratio, 1) if tds_ratio else None,
                "loan_amount": application.loan_amount,
                "loan_type": application.loan_type
            },
            "underwriting_metrics": {
                "gds_ratio": round(gds_ratio, 1) if gds_ratio else None,
                "tds_ratio": round(tds_ratio, 1) if tds_ratio else None,
                "stress_test_passed": stress_test_passed,
                "employment_stability_score": employment_stability_score,
                "credit_history_score": credit_history_score
            },
            "documentation": {
                "has_tax_returns": application.income is not None,
                "has_bank_statements": True,  # Assuming if application exists, documents were uploaded
                "has_employment_letter": application.employment_status is not None,
                "has_credit_report": application.credit_score is not None
            },
            "ai_analysis": {
                "confidence_score": round(overall_confidence, 1),
                "risk_assessment": "Low Risk" if overall_confidence > 80 else "Medium Risk" if overall_confidence > 60 else "High Risk",
                "recommendation": application.decision or "Pending Review"
            },
            "confidence_scores": confidence_scores
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching application analysis: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "AI-Powered Loan Underwriting API",
        "version": "1.0.0",
        "endpoints": {
            "upload_documents": "/upload-documents",
            "health": "/health",
            "applications": "/applications",
            "application_by_id": "/applications/{id}",
            "docs": "/docs"
        }
    } 