"""
LangChain-based Workflow Orchestrator for AI-Powered Loan Underwriting
Coordinates multiple specialized agents for comprehensive loan processing
"""

import os
import logging
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from fastapi import UploadFile

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.tools import BaseTool
from pydantic import BaseModel

from sqlalchemy.orm import Session
from app.models import Application
from app.schemas import UploadResponse, ParsedFields, Decision

# Import individual agents
from .document_upload_agent import DocumentUploadAgent
from .text_extractor_agent import TextExtractorAgent
from .llm_parser_agent import LLMParserAgent
from .rules_evaluator_agent import RulesEvaluatorAgent

logger = logging.getLogger(__name__)


class LangChainOrchestrator:
    """Orchestrates the complete loan underwriting workflow using LangChain tools"""
    
    def __init__(self):
        """Initialize the orchestrator with all required agents"""
        # Initialize individual agents
        self.document_agent = DocumentUploadAgent()
        self.text_agent = TextExtractorAgent()
        self.llm_agent = LLMParserAgent()
        self.rules_agent = RulesEvaluatorAgent()
        
        logger.info("LangChain Orchestrator initialized with all agents")
    
    async def process_application(
        self, 
        files: List[UploadFile], 
        db: Session,
        application_id: Optional[int] = None
    ) -> UploadResponse:
        """
        Process a complete loan application workflow using LangChain agents
        
        Args:
            files: List of UploadFile objects to process
            db: Database session
            application_id: Optional existing application ID for updates
            
        Returns:
            UploadResponse with complete application results
        """
        try:
            logger.info(f"Starting application processing for {len(files)} files")
            logger.info(f"Files type: {type(files)}")
            logger.info(f"First file type: {type(files[0]) if files else 'No files'}")
            logger.info(f"First file: {files[0] if files else 'No files'}")
            
            # Step 1: Document Upload Agent - Validate and prepare files
            logger.info("Step 1: Document upload validation...")
            upload_result = self.document_agent._run(files)
            if upload_result["status"] != "success":
                raise Exception(f"Document upload failed: {upload_result.get('message', 'Unknown error')}")
            
            file_paths = upload_result["file_paths"]
            logger.info(f"Successfully validated {len(file_paths)} files")
            
            # Step 2: Text Extraction Agent - Extract text from documents
            logger.info("Step 2: Text extraction...")
            text_result = self.text_agent._run(file_paths)
            if text_result["status"] != "success":
                raise Exception(f"Text extraction failed: {text_result.get('message', 'Unknown error')}")
            
            extracted_text = text_result["extracted_text"]
            if not extracted_text.strip():
                raise Exception("No text could be extracted from the uploaded documents")
            
            logger.info(f"Successfully extracted {text_result['text_length']} characters of text")
            
            # Step 3: LLM Parser Agent - Parse text and extract structured fields
            logger.info("Step 3: LLM parsing...")
            llm_result = self.llm_agent._run(extracted_text)
            if llm_result["status"] != "success":
                raise Exception(f"LLM parsing failed: {llm_result.get('message', 'Unknown error')}")
            
            extracted_fields = llm_result["extracted_fields"]
            confidence_scores = llm_result["confidence_scores"]
            
            logger.info(f"Successfully parsed {len(extracted_fields)} fields with confidence scores")
            
            # Step 4: Rules Evaluator Agent - Apply underwriting rules
            logger.info("Step 4: Rules evaluation...")
            rules_result = self.rules_agent._run(extracted_fields, confidence_scores)
            if rules_result["status"] != "success":
                raise Exception(f"Rules evaluation failed: {rules_result.get('message', 'Unknown error')}")
            
            decision = rules_result["decision"]
            score = rules_result["score"]
            reason = rules_result["reason"]
            
            # Get updated parsed_fields with calculated metrics
            updated_extracted_fields = rules_result.get("parsed_fields", extracted_fields)
            
            logger.info(f"Rules evaluation completed: {decision} with score {score}")
            logger.info(f"Calculated metrics - GDS: {updated_extracted_fields.get('gds_ratio')}, TDS: {updated_extracted_fields.get('tds_ratio')}, Stress Test: {updated_extracted_fields.get('stress_test_passed')}")
            
            # Step 5: Store results in database
            logger.info("Step 5: Storing results in database...")
            application = self._store_application(
                db, updated_extracted_fields, confidence_scores, decision, score, reason, extracted_text, application_id
            )
            
            # Step 6: Prepare response
            response = self._prepare_response(application, updated_extracted_fields, confidence_scores, rules_result)
            
            logger.info(f"Application processing completed successfully: {application.id}")
            return response
            
        except Exception as e:
            logger.error(f"Error in application processing: {e}")
            raise e
        
        finally:
            # Cleanup uploaded files
            try:
                if 'file_paths' in locals():
                    self.document_agent.cleanup_files(file_paths)
            except Exception as cleanup_error:
                logger.warning(f"File cleanup failed: {cleanup_error}")
    
    def _store_application(
        self, 
        db: Session, 
        extracted_fields: Dict[str, Any],
        confidence_scores: Dict[str, bool],
        decision: str,
        score: int,
        reason: str,
        raw_text: str,
        application_id: Optional[int] = None
    ) -> Application:
        """Store application results in database"""
        try:
            if application_id:
                # Update existing application
                application = db.query(Application).filter(Application.id == application_id).first()
                if not application:
                    raise Exception(f"Application {application_id} not found")
            else:
                # Create new application
                application = Application()
            
            # Update application fields
            application.full_name = extracted_fields.get("full_name")
            application.age = extracted_fields.get("age")
            application.marital_status = extracted_fields.get("marital_status")
            application.number_of_dependents = extracted_fields.get("number_of_dependents")
            application.visa_status = extracted_fields.get("visa_status")
            application.income = extracted_fields.get("income")
            application.credit_score = extracted_fields.get("credit_score")
            application.loan_amount = extracted_fields.get("loan_amount")
            application.loan_type = extracted_fields.get("loan_type")
            application.monthly_expenses = extracted_fields.get("monthly_expenses")
            application.down_payment = extracted_fields.get("down_payment")
            application.property_value = extracted_fields.get("property_value")
            application.employment_status = extracted_fields.get("employment_status")
            application.job_title = extracted_fields.get("job_title")
            application.employer_name = extracted_fields.get("employer_name")
            application.existing_loans = json.dumps(extracted_fields.get("existing_loans", []))
            
            # Store calculated underwriting metrics
            application.gds_ratio = extracted_fields.get("gds_ratio")
            application.tds_ratio = extracted_fields.get("tds_ratio")
            application.stress_test_passed = extracted_fields.get("stress_test_passed")
            application.employment_stability_score = extracted_fields.get("employment_stability_score")
            application.credit_history_score = extracted_fields.get("credit_history_score")
            
            # Store decision and results
            application.decision = decision
            application.score = score
            application.reason = reason
            application.raw_text = raw_text
            application.confidence_scores = json.dumps(confidence_scores)
            
            # Set application status
            if decision == "missing_documents":
                application.application_status = "incomplete"
            else:
                application.application_status = "completed"
            
            # Save to database
            if not application_id:
                db.add(application)
            
            db.commit()
            db.refresh(application)
            
            return application
            
        except Exception as e:
            db.rollback()
            logger.error(f"Database error: {e}")
            raise e
    
    def _prepare_response(
        self, 
        application: Application, 
        extracted_fields: Dict[str, Any],
        confidence_scores: Dict[str, bool],
        rules_result: Dict[str, Any]
    ) -> UploadResponse:
        """Prepare the API response"""
        # Create ParsedFields object with calculated metrics
        parsed_fields = ParsedFields(
            full_name=extracted_fields.get("full_name"),
            age=extracted_fields.get("age"),
            marital_status=extracted_fields.get("marital_status"),
            number_of_dependents=extracted_fields.get("number_of_dependents"),
            visa_status=extracted_fields.get("visa_status"),
            income=extracted_fields.get("income"),
            credit_score=extracted_fields.get("credit_score"),
            loan_amount=extracted_fields.get("loan_amount"),
            loan_type=extracted_fields.get("loan_type"),
            monthly_expenses=extracted_fields.get("monthly_expenses"),
            down_payment=extracted_fields.get("down_payment"),
            property_value=extracted_fields.get("property_value"),
            employment_status=extracted_fields.get("employment_status"),
            job_title=extracted_fields.get("job_title"),
            employer_name=extracted_fields.get("employer_name"),
            existing_loans=extracted_fields.get("existing_loans", []),
            # Include calculated underwriting metrics
            gds_ratio=extracted_fields.get("gds_ratio"),
            tds_ratio=extracted_fields.get("tds_ratio"),
            stress_test_passed=extracted_fields.get("stress_test_passed"),
            employment_stability_score=extracted_fields.get("employment_stability_score"),
            credit_history_score=extracted_fields.get("credit_history_score")
        )
        
        # Create Decision object
        decision = Decision(
            decision=rules_result["decision"],
            score=rules_result["score"],
            reason=rules_result["reason"]
        )
        
        # Create UploadResponse
        response = UploadResponse(
            application_id=application.id,
            status="success",
            decision=decision,
            parsed_fields=parsed_fields
        )
        
        return response
    
    async def get_application_status(self, application_id: int, db: Session) -> Dict[str, Any]:
        """Get application status by ID"""
        try:
            application = db.query(Application).filter(Application.id == application_id).first()
            
            if not application:
                return {"error": "Application not found"}
            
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
                "updated_at": application.updated_at.isoformat() if application.updated_at else None
            }
            
        except Exception as e:
            logger.error(f"Error getting application status: {e}")
            return {"error": str(e)}
    
    async def get_missing_document_recommendations(self, application_id: int, db: Session) -> Dict[str, Any]:
        """Get missing document recommendations for an existing application"""
        try:
            application = db.query(Application).filter(Application.id == application_id).first()
            
            if not application:
                return {"error": "Application not found"}
            
            # Convert application data to dictionary format for rules evaluation
            application_data = {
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
                "existing_loans": json.loads(application.existing_loans) if application.existing_loans else []
            }
            
            # Get missing document recommendations from rules evaluator
            missing_docs = self.rules_agent.get_missing_document_recommendations(application_data)
            
            # Add application-specific context
            missing_docs["application_id"] = application_id
            missing_docs["current_status"] = application.application_status
            missing_docs["current_decision"] = application.decision
            missing_docs["current_score"] = application.score
            
            return missing_docs
            
        except Exception as e:
            logger.error(f"Error getting missing document recommendations: {e}")
            return {"error": str(e)} 