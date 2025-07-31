from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class ApplicationBase(BaseModel):
    full_name: Optional[str] = None
    income: Optional[float] = None
    credit_score: Optional[int] = None
    visa_status: Optional[str] = None
    marital_status: Optional[str] = None
    loan_amount: Optional[float] = None
    loan_type: Optional[str] = None
    employment_status: Optional[str] = None
    job_title: Optional[str] = None
    employer_name: Optional[str] = None
    age: Optional[int] = None
    monthly_expenses: Optional[float] = None
    number_of_dependents: Optional[int] = None
    existing_loans: Optional[str] = None
    document_names: Optional[str] = None
    
    # New underwriting metrics fields
    gds_ratio: Optional[float] = None
    tds_ratio: Optional[float] = None
    stress_test_passed: Optional[bool] = None
    employment_stability_score: Optional[int] = None
    credit_history_score: Optional[int] = None

class ApplicationCreate(ApplicationBase):
    pass

class ApplicationResponse(ApplicationBase):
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
    full_name: Optional[str] = None
    income: Optional[float] = None
    credit_score: Optional[int] = None
    visa_status: Optional[str] = None
    marital_status: Optional[str] = None
    loan_amount: Optional[float] = None
    loan_type: Optional[str] = None
    employment_status: Optional[str] = None
    job_title: Optional[str] = None
    employer_name: Optional[str] = None
    age: Optional[int] = None
    monthly_expenses: Optional[float] = None
    number_of_dependents: Optional[int] = None
    existing_loans: Optional[List[str]] = None
    
    # New underwriting metrics fields
    gds_ratio: Optional[float] = None
    tds_ratio: Optional[float] = None
    stress_test_passed: Optional[bool] = None
    employment_stability_score: Optional[int] = None
    credit_history_score: Optional[int] = None
    
    # Confidence flags for each field
    is_confident: Dict[str, bool] = {}

class UnderwritingDecision(BaseModel):
    decision: str  # approved, conditional_approve, rework, rejected, missing_documents
    score: int
    reason: str
    missing_documents: Optional[Dict[str, Any]] = None  # Document recommendations

class UploadResponse(BaseModel):
    application_id: int
    extracted_fields: Dict[str, Any]
    decision: Dict[str, Any]
    confidence_scores: Dict[str, bool]
    message: str 