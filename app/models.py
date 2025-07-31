from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.sql import func
from .database import Base

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, nullable=True, index=True)  # Track returning users
    application_status = Column(String, default="incomplete")  # incomplete, complete, approved, rejected
    full_name = Column(String, nullable=True)
    income = Column(Float, nullable=True)
    credit_score = Column(Integer, nullable=True)
    visa_status = Column(String, nullable=True)
    marital_status = Column(String, nullable=True)
    loan_amount = Column(Float, nullable=True)
    loan_type = Column(String, nullable=True)
    employment_status = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    employer_name = Column(String, nullable=True)
    age = Column(Integer, nullable=True)
    monthly_expenses = Column(Float, nullable=True)
    number_of_dependents = Column(Integer, nullable=True)
    existing_loans = Column(Text, nullable=True)  # JSON string
    document_names = Column(Text, nullable=True)  # JSON string
    decision = Column(String, default="pending")  # pending, approved, rework, rejected, missing_documents
    score = Column(Integer, nullable=True)
    reason = Column(String, nullable=True)
    raw_text = Column(Text, nullable=True)  # Combined extracted text
    confidence_scores = Column(Text, nullable=True)  # JSON string of field confidence
    
    # New underwriting metrics fields
    gds_ratio = Column(Float, nullable=True)  # Gross Debt Service ratio
    tds_ratio = Column(Float, nullable=True)  # Total Debt Service ratio
    stress_test_passed = Column(Boolean, nullable=True)  # Whether applicant passes stress test
    employment_stability_score = Column(Integer, nullable=True)  # Employment stability score (0-100)
    credit_history_score = Column(Integer, nullable=True)  # Credit history score (0-100)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now()) 