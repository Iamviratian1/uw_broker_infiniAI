import os
import json
from typing import Dict, Any
from openai import OpenAI
from dotenv import load_dotenv
from ..schemas import ParsedFields

load_dotenv()

class LLMParserAgent:
    """Agent responsible for parsing text using OpenAI GPT and extracting structured fields"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            print("Warning: OPENAI_API_KEY not found. Using mock data for demonstration.")
            self.client = None
    
    def parse_text(self, combined_text: str) -> ParsedFields:
        """
        Parse combined text using OpenAI GPT to extract structured fields
        
        Args:
            combined_text: Combined text from all uploaded documents
            
        Returns:
            ParsedFields object with extracted information and confidence scores
        """
        if not self.client:
            # Return mock data if no API key is available
            return self._get_mock_parsed_fields()
        
        prompt = self._create_parsing_prompt(combined_text)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert loan application parser. Extract structured information from loan application documents and return it as valid JSON. Be precise and include confidence scores for each field."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            # Extract the response content
            response_text = response.choices[0].message.content.strip()
            
            # Parse the JSON response
            parsed_data = self._parse_json_response(response_text)
            
            return parsed_data
            
        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            # Return mock data if API call fails
            return self._get_mock_parsed_fields()
    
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
  "number_of_dependents": "number or unknown",
  "existing_loans": ["array of strings or empty array"],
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
    
    def _parse_json_response(self, response_text: str) -> ParsedFields:
        """Parse the JSON response from GPT and create ParsedFields object"""
        try:
            # Clean the response text to extract JSON
            response_text = response_text.strip()
            
            # Remove any markdown formatting if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            response_text = response_text.strip()
            
            # Parse JSON
            data = json.loads(response_text)
            
            # Helper function to convert "unknown" to None
            def clean_value(value):
                if value in ["unknown", "null", "", None]:
                    return None
                return value
            
            # Get confidence scores from the response
            confidence_scores = data.get("confidence_scores", {})
            
            # Helper function to determine confidence based on field value
            def get_confidence(field_name, field_value):
                # If confidence score is explicitly provided, use it
                if field_name in confidence_scores:
                    return confidence_scores[field_name]
                
                # Otherwise, determine confidence based on field value
                if field_value is None or field_value in ["unknown", "null", ""]:
                    return False
                return True
            
            # Create ParsedFields object with cleaned values
            parsed_fields = ParsedFields(
                full_name=clean_value(data.get("full_name")),
                income=clean_value(data.get("income")),
                credit_score=clean_value(data.get("credit_score")),
                visa_status=clean_value(data.get("visa_status")),
                marital_status=clean_value(data.get("marital_status")),
                loan_amount=clean_value(data.get("loan_amount")),
                loan_type=clean_value(data.get("loan_type")),
                employment_status=clean_value(data.get("employment_status")),
                job_title=clean_value(data.get("job_title")),
                employer_name=clean_value(data.get("employer_name")),
                age=clean_value(data.get("age")),
                monthly_expenses=clean_value(data.get("monthly_expenses")),
                number_of_dependents=clean_value(data.get("number_of_dependents")),
                existing_loans=data.get("existing_loans", []) if isinstance(data.get("existing_loans"), list) else [],
                is_confident={
                    "full_name": get_confidence("full_name", clean_value(data.get("full_name"))),
                    "income": get_confidence("income", clean_value(data.get("income"))),
                    "credit_score": get_confidence("credit_score", clean_value(data.get("credit_score"))),
                    "visa_status": get_confidence("visa_status", clean_value(data.get("visa_status"))),
                    "marital_status": get_confidence("marital_status", clean_value(data.get("marital_status"))),
                    "loan_amount": get_confidence("loan_amount", clean_value(data.get("loan_amount"))),
                    "loan_type": get_confidence("loan_type", clean_value(data.get("loan_type"))),
                    "employment_status": get_confidence("employment_status", clean_value(data.get("employment_status"))),
                    "job_title": get_confidence("job_title", clean_value(data.get("job_title"))),
                    "employer_name": get_confidence("employer_name", clean_value(data.get("employer_name"))),
                    "age": get_confidence("age", clean_value(data.get("age"))),
                    "monthly_expenses": get_confidence("monthly_expenses", clean_value(data.get("monthly_expenses"))),
                    "number_of_dependents": get_confidence("number_of_dependents", clean_value(data.get("number_of_dependents"))),
                    "existing_loans": get_confidence("existing_loans", data.get("existing_loans", []))
                }
            )
            
            return parsed_fields
            
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {e}")
            print(f"Response text: {response_text}")
            return ParsedFields()
        except Exception as e:
            print(f"Error creating ParsedFields: {e}")
            return ParsedFields() 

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
                "number_of_dependents": False,  # Not confident due to missing data
                "existing_loans": True
            }
        ) 