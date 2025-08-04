"""
Database models for the AI-Powered Loan Underwriting System
SQLAlchemy models for application data storage
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, func
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

from app.database import Base


class Application(Base):
    """
    Application model for storing loan application data
    
    This model stores all information related to a loan application including:
    - Personal information (name, age, marital status)
    - Financial information (income, credit score, loan amount)
    - Employment information (job title, employment status)
    - Underwriting metrics (GDS ratio, TDS ratio)
    - Application status and decision
    """
    __tablename__ = "applications"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Personal Information
    full_name = Column(String, nullable=True)
    age = Column(Integer, nullable=True)
    marital_status = Column(String, nullable=True)
    number_of_dependents = Column(Integer, nullable=True)
    visa_status = Column(String, nullable=True)
    
    # Financial Information
    income = Column(Float, nullable=True)
    credit_score = Column(Integer, nullable=True)
    loan_amount = Column(Float, nullable=True)
    loan_type = Column(String, nullable=True)
    monthly_expenses = Column(Float, nullable=True)
    down_payment = Column(Float, nullable=True)
    property_value = Column(Float, nullable=True)
    existing_loans = Column(Text, nullable=True)  # JSON string of existing loans
    
    # Employment Information
    employment_status = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    employer_name = Column(String, nullable=True)
    
    # Underwriting Metrics
    gds_ratio = Column(Float, nullable=True)  # Gross Debt Service ratio
    tds_ratio = Column(Float, nullable=True)  # Total Debt Service ratio
    stress_test_passed = Column(Boolean, nullable=True)
    employment_stability_score = Column(Integer, nullable=True)
    credit_history_score = Column(Integer, nullable=True)
    
    # Application Status and Decision
    application_status = Column(String, default="pending")  # pending, completed, missing_documents
    decision = Column(String, nullable=True)  # approve, reject, conditional_approve, rework
    score = Column(Integer, nullable=True)
    reason = Column(Text, nullable=True)
    
    # AI Processing Results
    raw_text = Column(Text, nullable=True)  # Combined extracted text from documents
    confidence_scores = Column(Text, nullable=True)  # JSON string of confidence scores
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now()) 