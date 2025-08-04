"""
LLM Parser Agent for AI-Powered Loan Underwriting System
Uses OpenAI GPT to parse and extract structured information from text
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional

from langchain.tools import BaseTool
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from pydantic import Field

from app.config import OPENAI_API_KEY, OPENAI_MODEL, OPENAI_TEMPERATURE
from app.schemas import ParsedFields

logger = logging.getLogger(__name__)


class LLMParserAgent(BaseTool):
    """Agent responsible for parsing text using OpenAI GPT and extracting structured fields"""
    
    name = "llm_parser_agent"
    description = "Parses text using OpenAI GPT to extract structured loan application fields"
    api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    client: Optional[ChatOpenAI] = Field(default=None, description="OpenAI client")
    
    def __init__(self):
        super().__init__()
        self.api_key = OPENAI_API_KEY
        if self.api_key:
            self.client = ChatOpenAI(
                model=OPENAI_MODEL,
                temperature=OPENAI_TEMPERATURE,
                api_key=self.api_key
            )
        else:
            logger.warning("OPENAI_API_KEY not found. Using mock data for demonstration.")
            self.client = None
    
    def _run(self, text: str) -> Dict[str, Any]:
        """
        Parse text using OpenAI GPT and extract structured fields
        
        Args:
            text: Raw text to parse
            
        Returns:
            Dictionary with extracted fields and confidence scores
        """
        try:
            if not text.strip():
                return {
                    "status": "error",
                    "message": "No text provided for parsing"
                }
            
            if not self.client:
                # Return mock data if no API key is available
                mock_result = self._get_mock_parsed_fields()
                # Convert ParsedFields object to dictionary format
                extracted_fields = {
                    "full_name": mock_result.full_name,
                    "income": mock_result.income,
                    "credit_score": mock_result.credit_score,
                    "visa_status": mock_result.visa_status,
                    "marital_status": mock_result.marital_status,
                    "loan_amount": mock_result.loan_amount,
                    "loan_type": mock_result.loan_type,
                    "employment_status": mock_result.employment_status,
                    "job_title": mock_result.job_title,
                    "employer_name": mock_result.employer_name,
                    "age": mock_result.age,
                    "monthly_expenses": mock_result.monthly_expenses,
                    "down_payment": mock_result.down_payment,
                    "property_value": mock_result.property_value,
                    "number_of_dependents": mock_result.number_of_dependents,
                    "existing_loans": mock_result.existing_loans
                }
                return {
                    "status": "success",
                    "extracted_fields": extracted_fields,
                    "confidence_scores": mock_result.is_confident,
                    "raw_response": "Mock data"
                }
            
            # Create the prompt
            prompt = self._create_parsing_prompt(text)
            
            # Get response from OpenAI
            response = self.client.invoke(prompt)
            
            # Parse the JSON response
            try:
                parsed_result = json.loads(response.content)
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM response as JSON: {e}")
                return {
                    "status": "error",
                    "message": f"Failed to parse LLM response: {e}"
                }
            
            # Validate the response structure
            if "extracted_fields" not in parsed_result or "confidence_scores" not in parsed_result:
                return {
                    "status": "error",
                    "message": "Invalid response structure from LLM"
                }
            
            # Convert numeric fields properly
            extracted_fields = parsed_result["extracted_fields"]
            confidence_scores = parsed_result["confidence_scores"]
            
            # Ensure numeric fields are properly converted
            numeric_fields = ["age", "number_of_dependents", "income", "credit_score", 
                            "loan_amount", "monthly_expenses", "down_payment", "property_value"]
            
            for field in numeric_fields:
                if field in extracted_fields and extracted_fields[field] is not None:
                    try:
                        if field in ["age", "number_of_dependents", "credit_score"]:
                            extracted_fields[field] = int(extracted_fields[field])
                        else:
                            extracted_fields[field] = float(extracted_fields[field])
                    except (ValueError, TypeError):
                        extracted_fields[field] = None
                        confidence_scores[field] = False
            
            return {
                "status": "success",
                "extracted_fields": extracted_fields,
                "confidence_scores": confidence_scores,
                "raw_response": response.content
            }
            
        except Exception as e:
            logger.error(f"LLM parsing error: {e}")
            return {
                "status": "error",
                "message": f"LLM parsing failed: {str(e)}"
            }
    
    def parse_text(self, combined_text: str) -> ParsedFields:
        """Legacy method for backward compatibility"""
        result = self._run(combined_text)
        
        if result["status"] != "success":
            # Return mock data if parsing failed
            return self._get_mock_parsed_fields()
        
        # Convert to ParsedFields object
        extracted_fields = result["extracted_fields"]
        confidence_scores = result["confidence_scores"]
        
        return ParsedFields(
            full_name=extracted_fields.get("full_name"),
            income=extracted_fields.get("income"),
            credit_score=extracted_fields.get("credit_score"),
            visa_status=extracted_fields.get("visa_status"),
            marital_status=extracted_fields.get("marital_status"),
            loan_amount=extracted_fields.get("loan_amount"),
            loan_type=extracted_fields.get("loan_type"),
            employment_status=extracted_fields.get("employment_status"),
            job_title=extracted_fields.get("job_title"),
            employer_name=extracted_fields.get("employer_name"),
            age=extracted_fields.get("age"),
            monthly_expenses=extracted_fields.get("monthly_expenses"),
            number_of_dependents=extracted_fields.get("number_of_dependents"),
            existing_loans=extracted_fields.get("existing_loans", []),
            is_confident=confidence_scores
        )
    
    def _create_parsing_prompt(self, text: str) -> str:
        """Create the prompt for GPT to parse the text"""
        return f"""You are a precise document parser for a Canadian mortgage loan underwriting system.

CRITICAL: You must extract ONLY factual data that is EXPLICITLY stated in the documents. NEVER guess, assume, or infer information.

FIELD EXTRACTION RULES:
- If a field is not explicitly mentioned, use "unknown"
- If a field is mentioned but unclear, use "unknown" 
- If a field is partially mentioned but incomplete, use "unknown"
- For numeric fields, extract only the number (no $, commas, or text)
- For text fields, use exact wording from documents
- For existing_loans, list as array of strings describing each loan found
- For dependents, look for: "dependents", "dependents claimed", "number of dependents", "children", "family members"

REQUIRED JSON FORMAT:
{{
  "extracted_fields": {{
    "full_name": "string or unknown",
    "income": "number or unknown", 
    "credit_score": "number or unknown",
    "visa_status": "string or unknown",
    "marital_status": "string or unknown", 
    "employment_status": "string or unknown",
    "job_title": "string or unknown",
    "employer_name": "string or unknown",
    "age": "number or unknown",
    "loan_amount": "number or unknown",
    "loan_type": "string or unknown",
    "monthly_expenses": "number or unknown",
    "down_payment": "number or unknown",
    "property_value": "number or unknown",
    "number_of_dependents": "number or unknown",
    "existing_loans": ["array of strings or empty array"]
  }},
  "confidence_scores": {{
    "full_name": true or false,
    "income": true or false,
    "credit_score": true or false,
    "visa_status": true or false,
    "marital_status": true or false,
    "employment_status": true or false,
    "job_title": true or false,
    "employer_name": true or false,
    "age": true or false,
    "loan_amount": true or false,
    "loan_type": true or false,
    "monthly_expenses": true or false,
    "down_payment": true or false,
    "property_value": true or false,
    "number_of_dependents": true or false,
    "existing_loans": true or false
  }}
}}

EXAMPLES:
- If income says "$75,000 annually" → "income": 75000, "confidence_scores": {{"income": true}}
- If credit score says "720" → "credit_score": 720, "confidence_scores": {{"credit_score": true}}
- If employment status not mentioned → "employment_status": "unknown", "confidence_scores": {{"employment_status": false}}
- If age says "35 years old" → "age": 35, "confidence_scores": {{"age": true}}
- If dependents says "Number of Dependents: 2" or "Dependents: 2" or "2 dependents" or "Dependents claimed: 2" or "dependents claimed: 2" → "number_of_dependents": 2, "confidence_scores": {{"number_of_dependents": true}}
- If existing loans says "Car loan $15,000, Student loan $25,000" → "existing_loans": ["Car loan: $15,000", "Student loan: $25,000"], "confidence_scores": {{"existing_loans": true}}

CONFIDENCE SCORING RULES:
- Set confidence to "true" if the field is clearly and explicitly stated in the document
- Set confidence to "false" if the field is missing, unclear, or marked as "unknown"
- For numeric fields, be confident if the number is clearly stated
- For text fields, be confident if the exact wording is found

DOCUMENT TEXT TO PARSE:
{text}

Return ONLY valid JSON, no explanations or additional text."""
    
    def _get_mock_parsed_fields(self) -> ParsedFields:
        """Return mock parsed fields for demonstration purposes"""
        return ParsedFields(
            full_name="Alice Johnson",
            income=82500,
            credit_score=745,
            visa_status="Permanent Resident",
            marital_status="Single",
            loan_amount=22000,
            loan_type="Personal Loan",
            employment_status="Full-time",
            job_title="Marketing Manager",
            employer_name="Global Corp",
            age=28,
            monthly_expenses=None,  # Missing from documents
            down_payment=None,  # Missing from documents
            property_value=None,  # Missing from documents
            number_of_dependents=None,  # Missing from documents
            existing_loans=["Student loan: $8,000 remaining"],
            is_confident={
                "full_name": True,
                "income": True,
                "credit_score": True,
                "visa_status": True,
                "marital_status": True,
                "loan_amount": True,
                "loan_type": True,
                "employment_status": True,
                "job_title": True,
                "employer_name": True,
                "age": True,
                "monthly_expenses": False,  # Not confident due to missing data
                "down_payment": False,  # Not confident due to missing data
                "property_value": False,  # Not confident due to missing data
                "number_of_dependents": False,  # Not confident due to missing data
                "existing_loans": True
            }
        ) 