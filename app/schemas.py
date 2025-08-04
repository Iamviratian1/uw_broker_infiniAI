"""
Pydantic schemas for the AI-Powered Loan Underwriting System
Data validation and serialization schemas for API requests and responses
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ApplicationBase(BaseModel):
    """Base schema for application data"""
    # Personal Information
    full_name: Optional[str] = None
    age: Optional[int] = None
    marital_status: Optional[str] = None
    number_of_dependents: Optional[int] = None
    visa_status: Optional[str] = None
    
    # Financial Information
    income: Optional[float] = None
    credit_score: Optional[int] = None
    loan_amount: Optional[float] = None
    loan_type: Optional[str] = None
    monthly_expenses: Optional[float] = None
    down_payment: Optional[float] = None
    property_value: Optional[float] = None
    existing_loans: Optional[str] = None  # JSON string of existing loans
    
    # Employment Information
    employment_status: Optional[str] = None
    job_title: Optional[str] = None
    employer_name: Optional[str] = None
    
    # Underwriting Metrics
    gds_ratio: Optional[float] = None
    tds_ratio: Optional[float] = None
    stress_test_passed: Optional[bool] = None
    employment_stability_score: Optional[int] = None
    credit_history_score: Optional[int] = None


class ApplicationCreate(ApplicationBase):
    """Schema for creating a new application"""
    pass


class ApplicationResponse(ApplicationBase):
    """Schema for application response data"""
    id: int
    decision: str
    score: Optional[int] = None
    reason: Optional[str] = None
    raw_text: Optional[str] = None
    confidence_scores: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ParsedFields(BaseModel):
    """Schema for parsed fields from document analysis"""
    # Personal Information
    full_name: Optional[str] = None
    age: Optional[int] = None
    marital_status: Optional[str] = None
    number_of_dependents: Optional[int] = None
    visa_status: Optional[str] = None
    
    # Financial Information
    income: Optional[float] = None
    credit_score: Optional[int] = None
    loan_amount: Optional[float] = None
    loan_type: Optional[str] = None
    monthly_expenses: Optional[float] = None
    down_payment: Optional[float] = None
    property_value: Optional[float] = None
    
    # Employment Information
    employment_status: Optional[str] = None
    job_title: Optional[str] = None
    employer_name: Optional[str] = None
    
    # Underwriting Metrics
    gds_ratio: Optional[float] = None
    tds_ratio: Optional[float] = None
    stress_test_passed: Optional[bool] = None
    employment_stability_score: Optional[int] = None
    credit_history_score: Optional[int] = None
    
    # Additional fields
    existing_loans: Optional[List[str]] = None
    
    # Confidence flags for each field
    is_confident: Dict[str, bool] = {}


class Decision(BaseModel):
    """Schema for underwriting decision"""
    decision: str  # approve, reject, pending, missing_documents
    score: int
    reason: str


class UnderwritingDecision(BaseModel):
    """Schema for comprehensive underwriting decision"""
    decision: str  # approve, reject, pending, missing_documents, conditional_approve, rework
    score: int
    reason: str
    missing_documents: Optional[Dict[str, Any]] = None


class UploadResponse(BaseModel):
    """Schema for document upload response"""
    application_id: int
    status: str
    decision: Decision
    parsed_fields: ParsedFields 