import json
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import UploadFile

from .document_upload_agent import DocumentUploadAgent
from .text_extractor_agent import TextExtractorAgent
from .llm_parser_agent import LLMParserAgent
from .rules_evaluator_agent import RulesEvaluatorAgent
from ..models import Application
from ..schemas import ParsedFields, UnderwritingDecision, UploadResponse

class WorkflowOrchestrator:
    """Orchestrates the complete loan underwriting workflow"""
    
    def __init__(self):
        self.document_agent = DocumentUploadAgent()
        self.text_agent = TextExtractorAgent()
        self.llm_agent = LLMParserAgent()
        self.rules_agent = RulesEvaluatorAgent()
    
    async def process_application(
        self, 
        files: List[UploadFile], 
        db: Session,
        application_id: int = None
    ) -> UploadResponse:
        """
        Process a complete loan application workflow
        
        Args:
            files: List of uploaded files
            db: Database session
            
        Returns:
            UploadResponse with complete application results
        """
        file_paths = []
        
        try:
            # Step 1: Document Upload Agent
            print("Step 1: Processing document uploads...")
            file_paths = self.document_agent.process_uploads(files)
            
            # Step 2: Text Extraction Agent
            print("Step 2: Extracting text from documents...")
            combined_text = self.text_agent.extract_text_from_files(file_paths)
            
            if not combined_text.strip():
                raise Exception("No text could be extracted from the uploaded documents")
            
            # Step 3: LLM Parser Agent
            print("Step 3: Parsing text with LLM...")
            parsed_fields = self.llm_agent.parse_text(combined_text)
            
            # Step 3.5: For returning users, merge with existing data
            if application_id:
                existing_app = db.query(Application).filter(
                    Application.id == application_id,
                    Application.application_status == "incomplete"
                ).first()
                
                if existing_app:
                    print(f"Merging new data with existing application {existing_app.id}")
                    # Merge parsed fields with existing data
                    parsed_fields = self._merge_parsed_fields(parsed_fields, existing_app)
            
            # Step 4: Rules Evaluator Agent
            print("Step 4: Evaluating against underwriting rules...")
            decision = self.rules_agent.evaluate_application(parsed_fields)
            
            # Add missing document recommendations if applicable
            if decision.decision == "missing_documents":
                data = self.rules_agent._parsed_fields_to_dict(parsed_fields)
                print(f"DEBUG: Parsed data for document analysis: {data}")
                
                # Get missing document recommendations using the new method
                missing_docs = self.rules_agent.get_missing_document_recommendations(data)
                print(f"DEBUG: Missing document recommendations: {missing_docs}")
                decision.missing_documents = missing_docs
            
            # Step 5: Store in Database
            print("Step 5: Storing results in database...")
            application = self._store_application(
                db, parsed_fields, decision, combined_text, application_id
            )
            
            # Step 6: Prepare Response
            response = self._prepare_response(application, parsed_fields, decision, application_id)
            
            return response
            
        except Exception as e:
            print(f"Error in workflow: {e}")
            # Clean up files on error
            if file_paths:
                self.document_agent.cleanup_files(file_paths)
            raise e
        
        finally:
            # Clean up uploaded files
            if file_paths:
                self.document_agent.cleanup_files(file_paths)
    
    def _store_application(
        self, 
        db: Session, 
        parsed_fields: ParsedFields, 
        decision: UnderwritingDecision, 
        raw_text: str,
        application_id: int = None
    ) -> Application:
        """Store application data in the database with retry logic"""
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                return self._store_application_internal(db, parsed_fields, decision, raw_text, application_id)
            except Exception as e:
                retry_count += 1
                if retry_count >= max_retries:
                    raise e
                print(f"Database connection error, retrying ({retry_count}/{max_retries}): {e}")
                # Small delay before retry
                import time
                time.sleep(1)
    
    def _store_application_internal(
        self, 
        db: Session, 
        parsed_fields: ParsedFields, 
        decision: UnderwritingDecision, 
        raw_text: str,
        application_id: int = None
    ) -> Application:
        """Store application data in the database (internal method)"""
        
        # Convert existing_loans to JSON string
        existing_loans_json = json.dumps(parsed_fields.existing_loans) if parsed_fields.existing_loans else "[]"
        
        # Convert confidence scores to JSON string
        confidence_scores_json = json.dumps(parsed_fields.is_confident) if parsed_fields.is_confident else "{}"
        
        # Check if this is a returning user with an existing incomplete application
        if application_id:
            existing_app = db.query(Application).filter(
                Application.id == application_id,
                Application.application_status == "incomplete"
            ).first()
            
            if existing_app:
                # Update existing application with new information
                print(f"Updating existing application {existing_app.id}")
                
                # Merge new information with existing data
                existing_app.full_name = parsed_fields.full_name or existing_app.full_name
                existing_app.income = parsed_fields.income or existing_app.income
                existing_app.credit_score = parsed_fields.credit_score or existing_app.credit_score
                existing_app.visa_status = parsed_fields.visa_status or existing_app.visa_status
                existing_app.marital_status = parsed_fields.marital_status or existing_app.marital_status
                existing_app.loan_amount = parsed_fields.loan_amount or existing_app.loan_amount
                existing_app.loan_type = parsed_fields.loan_type or existing_app.loan_type
                existing_app.employment_status = parsed_fields.employment_status or existing_app.employment_status
                existing_app.job_title = parsed_fields.job_title or existing_app.job_title
                existing_app.employer_name = parsed_fields.employer_name or existing_app.employer_name
                existing_app.age = parsed_fields.age or existing_app.age
                existing_app.monthly_expenses = parsed_fields.monthly_expenses or existing_app.monthly_expenses
                existing_app.number_of_dependents = parsed_fields.number_of_dependents or existing_app.number_of_dependents
                existing_app.existing_loans = existing_loans_json or existing_app.existing_loans
                
                # Update document names (append new documents)
                existing_docs = json.loads(existing_app.document_names) if existing_app.document_names else []
                new_docs = self.text_agent.get_processed_files()
                updated_docs = existing_docs + new_docs
                existing_app.document_names = json.dumps(updated_docs)
                
                # Update decision and status
                existing_app.decision = decision.decision
                existing_app.score = decision.score
                existing_app.reason = decision.reason
                existing_app.raw_text = raw_text
                existing_app.confidence_scores = confidence_scores_json
                existing_app.application_status = "complete" if decision.decision not in ["missing_documents", "pending"] else "incomplete"
                
                # Update underwriting metrics
                existing_app.gds_ratio = parsed_fields.gds_ratio or existing_app.gds_ratio
                existing_app.tds_ratio = parsed_fields.tds_ratio or existing_app.tds_ratio
                existing_app.stress_test_passed = parsed_fields.stress_test_passed if parsed_fields.stress_test_passed is not None else existing_app.stress_test_passed
                existing_app.employment_stability_score = parsed_fields.employment_stability_score or existing_app.employment_stability_score
                existing_app.credit_history_score = parsed_fields.credit_history_score or existing_app.credit_history_score
                
                db.commit()
                db.refresh(existing_app)
                return existing_app
        
        # Create new application record (for new users or when no incomplete application exists)
        application = Application(
            full_name=parsed_fields.full_name,
            income=parsed_fields.income,
            credit_score=parsed_fields.credit_score,
            visa_status=parsed_fields.visa_status,
            marital_status=parsed_fields.marital_status,
            loan_amount=parsed_fields.loan_amount,
            loan_type=parsed_fields.loan_type,
            employment_status=parsed_fields.employment_status,
            job_title=parsed_fields.job_title,
            employer_name=parsed_fields.employer_name,
            age=parsed_fields.age,
            monthly_expenses=parsed_fields.monthly_expenses,
            number_of_dependents=parsed_fields.number_of_dependents,
            existing_loans=existing_loans_json,
            document_names=json.dumps(self.text_agent.get_processed_files()),
            decision=decision.decision,
            score=decision.score,
            reason=decision.reason,
            raw_text=raw_text,
            confidence_scores=confidence_scores_json,
            application_status="complete" if decision.decision not in ["missing_documents", "pending"] else "incomplete",
            # New underwriting metrics fields
            gds_ratio=parsed_fields.gds_ratio,
            tds_ratio=parsed_fields.tds_ratio,
            stress_test_passed=parsed_fields.stress_test_passed,
            employment_stability_score=parsed_fields.employment_stability_score,
            credit_history_score=parsed_fields.credit_history_score
        )
        
        db.add(application)
        db.commit()
        db.refresh(application)
        
        return application
    
    def _merge_parsed_fields(self, new_fields: ParsedFields, existing_app: Application) -> ParsedFields:
        """Merge new parsed fields with existing application data"""
        from ..schemas import ParsedFields
        import json
        
        # Create a new ParsedFields object with merged data
        merged_fields = ParsedFields()
        
        # Merge fields - prefer new data if available, otherwise use existing
        merged_fields.full_name = new_fields.full_name or existing_app.full_name
        merged_fields.income = new_fields.income or existing_app.income
        merged_fields.credit_score = new_fields.credit_score or existing_app.credit_score
        merged_fields.visa_status = new_fields.visa_status or existing_app.visa_status
        merged_fields.marital_status = new_fields.marital_status or existing_app.marital_status
        merged_fields.loan_amount = new_fields.loan_amount or existing_app.loan_amount
        merged_fields.loan_type = new_fields.loan_type or existing_app.loan_type
        merged_fields.employment_status = new_fields.employment_status or existing_app.employment_status
        merged_fields.job_title = new_fields.job_title or existing_app.job_title
        merged_fields.employer_name = new_fields.employer_name or existing_app.employer_name
        merged_fields.age = new_fields.age or existing_app.age
        merged_fields.monthly_expenses = new_fields.monthly_expenses or existing_app.monthly_expenses
        merged_fields.number_of_dependents = new_fields.number_of_dependents or existing_app.number_of_dependents
        
        # Merge existing loans
        existing_loans = json.loads(existing_app.existing_loans) if existing_app.existing_loans else []
        new_loans = new_fields.existing_loans or []
        merged_fields.existing_loans = list(set(existing_loans + new_loans))  # Remove duplicates
        
        # Merge confidence scores
        existing_confidence = json.loads(existing_app.confidence_scores) if existing_app.confidence_scores else {}
        new_confidence = new_fields.is_confident or {}
        merged_fields.is_confident = {**existing_confidence, **new_confidence}  # New confidence overrides old
        
        # Merge underwriting metrics (prefer new values if available)
        merged_fields.gds_ratio = new_fields.gds_ratio or existing_app.gds_ratio
        merged_fields.tds_ratio = new_fields.tds_ratio or existing_app.tds_ratio
        merged_fields.stress_test_passed = new_fields.stress_test_passed if new_fields.stress_test_passed is not None else existing_app.stress_test_passed
        merged_fields.employment_stability_score = new_fields.employment_stability_score or existing_app.employment_stability_score
        merged_fields.credit_history_score = new_fields.credit_history_score or existing_app.credit_history_score
        
        return merged_fields
    
    def _prepare_response(
        self, 
        application: Application, 
        parsed_fields: ParsedFields, 
        decision: UnderwritingDecision,
        application_id: int = None
    ) -> UploadResponse:
        """Prepare the final response"""
        
        # Convert parsed fields to dictionary
        extracted_fields = {
            "full_name": parsed_fields.full_name,
            "income": parsed_fields.income,
            "credit_score": parsed_fields.credit_score,
            "visa_status": parsed_fields.visa_status,
            "marital_status": parsed_fields.marital_status,
            "loan_amount": parsed_fields.loan_amount,
            "loan_type": parsed_fields.loan_type,
            "employment_status": parsed_fields.employment_status,
            "job_title": parsed_fields.job_title,
            "employer_name": parsed_fields.employer_name,
            "age": parsed_fields.age,
            "monthly_expenses": parsed_fields.monthly_expenses,
            "number_of_dependents": parsed_fields.number_of_dependents,
            "existing_loans": parsed_fields.existing_loans
        }
        
        # Prepare decision data
        decision_data = {
            "decision": decision.decision,
            "score": decision.score,
            "reason": decision.reason
        }
        
        # Prepare confidence scores
        confidence_scores = parsed_fields.is_confident or {}
        
        return UploadResponse(
            application_id=application.id,
            extracted_fields=extracted_fields,
            decision=decision_data,
            confidence_scores=confidence_scores,
            message=f"Application processed successfully. Decision: {decision.decision}"
        ) 