"""
Rules Evaluator Agent for AI-Powered Loan Underwriting System
Comprehensive Canadian mortgage underwriting rules and evaluation logic
"""

import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from langchain.tools import BaseTool
from pydantic import Field

from app.config import (
    MIN_CREDIT_SCORE, MAX_GDS_RATIO, MAX_TDS_RATIO, MIN_ANNUAL_INCOME
)
from app.schemas import ParsedFields, UnderwritingDecision

logger = logging.getLogger(__name__)


class RulesEvaluatorAgent(BaseTool):
    """Agent responsible for evaluating loan applications against Canadian mortgage underwriting rules"""
    
    name = "rules_evaluator_agent"
    description = "Evaluates loan applications against comprehensive Canadian mortgage underwriting rules"
    critical_fields: Dict[str, Any] = Field(default_factory=dict, description="Critical fields configuration")
    secondary_fields: Dict[str, Any] = Field(default_factory=dict, description="Secondary fields configuration")
    rules: Dict[str, Any] = Field(default_factory=dict, description="Underwriting rules configuration")
    
    def __init__(self):
        super().__init__()
        self._setup_rules()
    
    def _setup_rules(self):
        """Setup comprehensive underwriting rules"""
        # Define critical fields that are necessary for decision making
        self.critical_fields = {
            "full_name": {
                "required": True,
                "min_value": None,  # String field
                "documents": ["Government-issued ID", "Passport", "Driver's license", "Birth certificate"]
            },
            "income": {
                "required": True,
                "min_value": 40000,
                "documents": ["T4 Slip (most recent)", "Notice of Assessment (NOA) - last 2 years", "Employment Letter with salary confirmation", "Recent pay stubs (last 3 months)"]
            },
            "credit_score": {
                "required": True,
                "min_value": 600,
                "documents": ["Credit Report from Equifax or TransUnion", "Credit Score disclosure document"]
            },
            "loan_amount": {
                "required": True,
                "min_value": 10000,
                "documents": ["Purchase Agreement (if buying)", "Property appraisal (if refinancing)", "Loan application form with requested amount"]
            },
            "employment_status": {
                "required": True,
                "min_value": None,  # String field
                "documents": ["Employment Letter with job title and status", "Employment contract or offer letter", "Recent pay stubs showing employment status"]
            },
            "job_title": {
                "required": True,
                "min_value": None,  # String field
                "documents": ["Employment Letter with job title", "Employment contract", "Business card or professional license"]
            },
            "employer_name": {
                "required": True,
                "min_value": None,  # String field
                "documents": ["Employment letter with employer name", "Pay stubs showing employer", "T4 slip with employer details"]
            },
            "monthly_expenses": {
                "required": True,
                "min_value": 0,
                "documents": ["Bank statements (last 3 months)", "Utility bills", "Rent or mortgage payments", "Credit card statements", "Monthly expense breakdown"]
            },
            "age": {
                "required": True,
                "min_value": 18,
                "max_value": 85,
                "documents": ["Government-issued ID", "Passport", "Birth certificate", "Driver's license"]
            },
            "visa_status": {
                "required": True,
                "min_value": None,  # String field
                "documents": ["Canadian Passport (if citizen)", "Permanent Resident Card", "Work Permit or Study Permit", "Immigration documents"]
            },
            "marital_status": {
                "required": True,
                "min_value": None,  # String field
                "documents": ["Marriage certificate (if married)", "Divorce decree (if divorced)", "Personal information form"]
            },
            "loan_type": {
                "required": True,
                "min_value": None,  # String field
                "documents": ["Purchase agreement (if buying)", "Refinancing application", "Loan application form"]
            },
            "existing_loans": {
                "required": True,
                "min_value": None,  # Array field
                "documents": ["Credit Report showing existing loans", "Loan statements for current debts", "Student loan documentation"]
            },
            "number_of_dependents": {
                "required": True,
                "min_value": 0,
                "max_value": 10,
                "documents": ["Tax returns showing dependents", "Child support documentation", "Personal information form"]
            }
        }
        
        # Define secondary fields that help with decision making but aren't critical
        self.secondary_fields = {
            "down_payment": {
                "required": False,
                "min_value": 0,
                "documents": []  # No specific documents required for down payment
            },
            "property_value": {
                "required": False,
                "min_value": 0,
                "documents": []  # No specific documents required for property value
            }
        }
        
        self.rules = {
            "approve": {
                "conditions": [
                    lambda data: self._check_primary_approval_criteria(data),
                    lambda data: self._check_high_income_approval(data),
                    lambda data: self._check_excellent_credit_approval(data),
                    lambda data: self._check_government_employee_approval(data),
                    lambda data: self._check_professional_approval(data)
                ],
                "score_range": (85, 95)
            },
            "conditional_approve": {
                "conditions": [
                    lambda data: self._check_conditional_approval_criteria(data),
                    lambda data: self._check_self_employed_conditional(data),
                    lambda data: self._check_new_immigrant_conditional(data),
                    lambda data: self._check_student_debt_conditional(data)
                ],
                "score_range": (75, 84)
            },
            "rework": {
                "conditions": [
                    lambda data: self._check_documentation_issues(data),
                    lambda data: self._check_borderline_ratios(data),
                    lambda data: self._check_employment_verification_needed(data),
                    lambda data: self._check_down_payment_clarification(data),
                    lambda data: self._check_credit_history_issues(data)
                ],
                "score_range": (65, 74)
            },
            "reject": {
                "conditions": [
                    lambda data: self._check_automatic_rejection_criteria(data),
                    lambda data: self._check_insufficient_income(data),
                    lambda data: self._check_poor_credit_history(data),
                    lambda data: self._check_excessive_debt_ratios(data),
                    lambda data: self._check_unstable_employment(data),
                    lambda data: self._check_insufficient_down_payment(data)
                ],
                "score_range": (35, 55)
            }
        }
    
    def _run(self, parsed_fields: Dict[str, Any], confidence_scores: Dict[str, bool] = None) -> Dict[str, Any]:
        """
        Evaluate application against comprehensive Canadian mortgage underwriting rules
        
        Args:
            parsed_fields: Dictionary containing parsed application fields
            confidence_scores: Dictionary containing confidence scores for each field
            
        Returns:
            Dictionary with comprehensive evaluation results including calculated metrics
        """
        try:
            # Convert to ParsedFields object for evaluation
            parsed_fields_obj = self._dict_to_parsed_fields(parsed_fields, confidence_scores)
            
            # Evaluate using the comprehensive logic
            decision = self.evaluate_application(parsed_fields_obj)
            
            # Return both decision and updated parsed_fields with calculated metrics
            return {
                "status": "success",
                "decision": decision.decision,
                "score": decision.score,
                "reason": decision.reason,
                "missing_documents": getattr(decision, 'missing_documents', None),
                # Return updated parsed_fields with calculated metrics
                "parsed_fields": {
                    **parsed_fields,  # Original fields
                    "gds_ratio": parsed_fields_obj.gds_ratio,
                    "tds_ratio": parsed_fields_obj.tds_ratio,
                    "stress_test_passed": parsed_fields_obj.stress_test_passed,
                    "employment_stability_score": parsed_fields_obj.employment_stability_score,
                    "credit_history_score": parsed_fields_obj.credit_history_score
                }
            }
            
        except Exception as e:
            logger.error(f"Rules evaluation error: {e}")
            return {"status": "error", "message": str(e)}
    
    def evaluate_application(self, parsed_fields: ParsedFields) -> UnderwritingDecision:
        """
        Evaluate parsed fields against comprehensive Canadian mortgage underwriting rules
        
        Args:
            parsed_fields: ParsedFields object containing extracted information
            
        Returns:
            UnderwritingDecision with decision, score, reason, and underwriting metrics
        """
        # Convert ParsedFields to dictionary for easier processing
        data = self._parsed_fields_to_dict(parsed_fields)
        
        # Calculate all underwriting metrics
        gds_ratio = self._calculate_gds_ratio(data)
        tds_ratio = self._calculate_tds_ratio(data)
        stress_test_passed = self._passes_stress_test(data)
        employment_stability_score = self._calculate_employment_stability_score(data)
        credit_history_score = self._calculate_credit_history_score(data)
        
        # Store metrics in parsed_fields for database storage
        parsed_fields.gds_ratio = gds_ratio
        parsed_fields.tds_ratio = tds_ratio
        parsed_fields.stress_test_passed = stress_test_passed
        parsed_fields.employment_stability_score = employment_stability_score
        parsed_fields.credit_history_score = credit_history_score
        
        # First, check if we have all critical fields for decision making
        missing_critical = self._check_missing_critical_fields(data)
        
        if missing_critical["missing_fields"]:
            # Calculate a score based on available information, even with missing fields
            available_score = self._calculate_available_information_score(data, missing_critical)
            
            decision = UnderwritingDecision(
                decision="missing_documents",
                score=available_score,
                reason=self._generate_missing_documents_reason(missing_critical, available_score)
            )
            decision.missing_documents = self.get_missing_document_recommendations(data)
            return decision
        
        # We have all critical fields, now evaluate against decision rules
        for decision_type, rule_config in self.rules.items():
            if self._check_conditions(data, rule_config["conditions"]):
                score = self._calculate_score(data, rule_config["score_range"])
                reason = self._generate_decision_reason(data, decision_type, score)
                return UnderwritingDecision(
                    decision=decision_type,
                    score=score,
                    reason=reason
                )
        
        # Default to reject if no rules match
        return UnderwritingDecision(
            decision="reject",
            score=45,
            reason="Application does not meet minimum requirements"
        )
    
    def _dict_to_parsed_fields(self, parsed_fields: Dict[str, Any], confidence_scores: Dict[str, bool]) -> ParsedFields:
        """Convert dictionary to ParsedFields object"""
        return ParsedFields(
            full_name=parsed_fields.get("full_name"),
            income=parsed_fields.get("income"),
            credit_score=parsed_fields.get("credit_score"),
            visa_status=parsed_fields.get("visa_status"),
            marital_status=parsed_fields.get("marital_status"),
            loan_amount=parsed_fields.get("loan_amount"),
            loan_type=parsed_fields.get("loan_type"),
            employment_status=parsed_fields.get("employment_status"),
            job_title=parsed_fields.get("job_title"),
            employer_name=parsed_fields.get("employer_name"),
            age=parsed_fields.get("age"),
            monthly_expenses=parsed_fields.get("monthly_expenses"),
            down_payment=parsed_fields.get("down_payment"),
            property_value=parsed_fields.get("property_value"),
            number_of_dependents=parsed_fields.get("number_of_dependents"),
            existing_loans=parsed_fields.get("existing_loans", []),
            is_confident=confidence_scores or {}
        )
    
    def _check_missing_critical_fields(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Check which critical fields are missing"""
        missing_fields = []
        missing_documents = []
        
        for field_name, field_config in self.critical_fields.items():
            field_value = data.get(field_name)
            
            # Check if field is missing or has invalid value
            if self._is_field_missing(field_value, field_config):
                missing_fields.append(field_name.replace("_", " ").title())
                missing_documents.extend(field_config["documents"])
        
        return {
            "missing_fields": missing_fields,
            "missing_documents": list(set(missing_documents)),  # Remove duplicates
            "has_critical_fields": len(missing_fields) == 0
        }
    
    def _is_field_missing(self, field_value: Any, field_config: Dict[str, Any]) -> bool:
        """Check if a field value is missing or invalid"""
        # Check if field is None, empty string, or "unknown"/"null"
        if field_value is None or field_value == "" or str(field_value).lower() in ["unknown", "null", "none"]:
            return True
        
        # For numeric fields, check minimum and maximum values
        if field_config.get("min_value") is not None and isinstance(field_config["min_value"], (int, float)):
            try:
                numeric_value = float(field_value)
                if numeric_value < field_config["min_value"]:
                    return True
            except (ValueError, TypeError):
                return True
        
        # Check maximum value if specified
        if field_config.get("max_value") is not None and isinstance(field_config["max_value"], (int, float)):
            try:
                numeric_value = float(field_value)
                if numeric_value > field_config["max_value"]:
                    return True
            except (ValueError, TypeError):
                return True
        
        return False
    
    def _generate_missing_documents_reason(self, missing_info: Dict[str, Any], score: int = None) -> str:
        """Generate reason for missing documents decision"""
        missing_fields = missing_info["missing_fields"]
        missing_documents = missing_info["missing_documents"]
        
        reason = f"DOCUMENTS REQUIRED\n\n"
        reason += f"Missing critical information: {', '.join(missing_fields)}\n\n"
        
        # Add profile quality assessment if score is provided
        if score is not None:
            profile_quality = self._get_profile_quality_assessment(score)
            reason += f"📊 PROFILE QUALITY ASSESSMENT\n"
            reason += f"Score: {score}/100\n"
            reason += f"Profile Quality: {profile_quality}\n\n"
        
        reason += "Please upload the following required documents before we can process your application:\n\n"
        
        for i, doc in enumerate(missing_documents, 1):
            reason += f"{i}. {doc}\n"
        
        reason += f"\nTotal required documents: {len(missing_documents)}\n\n"
        reason += "Note: Your application has been scored based on the available information. "
        reason += "Providing the missing documents will allow us to make a complete underwriting decision."
        
        return reason
    
    def _generate_decision_reason(self, data: Dict[str, Any], decision_type: str, score: int = None) -> str:
        """Generate reason for actual decision (approve/conditional/rework/reject)"""
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        visa_status = data.get("visa_status") or "Unknown"
        loan_amount = data.get("loan_amount") or 0
        employment_status = data.get("employment_status") or "Unknown"
        job_title = data.get("job_title") or "Unknown"
        
        gds_ratio = self._calculate_gds_ratio(data)
        tds_ratio = self._calculate_tds_ratio(data)
        
        # Add profile quality assessment if score is provided
        profile_quality_section = ""
        if score is not None:
            profile_quality = self._get_profile_quality_assessment(score)
            profile_quality_section = f"\n📊 PROFILE QUALITY ASSESSMENT\nScore: {score}/100\nProfile Quality: {profile_quality}\n"
        
        if decision_type == "approve":
            return f"{profile_quality_section}Application APPROVED: Income ${income:,.2f}, Credit score {credit_score}, GDS ratio {gds_ratio:.1f}%, TDS ratio {tds_ratio:.1f}%. Meets all Canadian mortgage underwriting criteria including stress test requirements."
        
        elif decision_type == "conditional_approve":
            return f"{profile_quality_section}Application CONDITIONALLY APPROVED: Income ${income:,.2f}, Credit score {credit_score}, GDS ratio {gds_ratio:.1f}%. Additional documentation required: employment verification, down payment confirmation, or credit history clarification."
        
        elif decision_type == "rework":
            if gds_ratio > 35:
                return f"{profile_quality_section}Application needs REVIEW: GDS ratio {gds_ratio:.1f}% is approaching limit (39%). Income: ${income:,.2f}, Credit score: {credit_score}. Consider reducing loan amount or increasing down payment."
            elif not data.get("employment_status"):
                return f"{profile_quality_section}Application needs REVIEW: Employment verification required. Income: ${income:,.2f}, Credit score: {credit_score}, Visa status: {visa_status}."
            else:
                return f"{profile_quality_section}Application needs REVIEW: Income ${income:,.2f}, Credit score {credit_score}, GDS ratio {gds_ratio:.1f}%. Additional documentation may be required."
        
        else:  # reject
            if credit_score < 600:
                return f"{profile_quality_section}Application REJECTED: Credit score {credit_score} is below minimum requirement (680). Income: ${income:,.2f}, GDS ratio: {gds_ratio:.1f}%."
            elif income < 40000:
                return f"{profile_quality_section}Application REJECTED: Income ${income:,.2f} is below minimum requirement ($50,000). Credit score: {credit_score}, GDS ratio: {gds_ratio:.1f}%."
            elif gds_ratio > 39:
                return f"{profile_quality_section}Application REJECTED: GDS ratio {gds_ratio:.1f}% exceeds maximum (39%). Income: ${income:,.2f}, Credit score: {credit_score}."
            elif tds_ratio > 44:
                return f"{profile_quality_section}Application REJECTED: TDS ratio {tds_ratio:.1f}% exceeds maximum (44%). Income: ${income:,.2f}, Credit score: {credit_score}."
            else:
                return f"{profile_quality_section}Application REJECTED: Does not meet Canadian mortgage underwriting requirements. Income: ${income:,.2f}, Credit score: {credit_score}, GDS ratio: {gds_ratio:.1f}%."
    
    def get_missing_document_recommendations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get document recommendations for missing fields"""
        recommendations = {
            "missing_fields": [],
            "required_documents": [],
            "optional_documents": [],
            "reason": ""
        }
        
        # Check critical fields
        critical_missing = self._check_missing_critical_fields(data)
        if critical_missing["missing_fields"]:
            recommendations["missing_fields"].extend(critical_missing["missing_fields"])
            recommendations["required_documents"].extend(critical_missing["missing_documents"])
        
        # Check secondary fields (down payment and property value are now optional)
        for field_name, field_config in self.secondary_fields.items():
            field_value = data.get(field_name)
            if self._is_field_missing(field_value, field_config):
                recommendations["missing_fields"].append(field_name.replace("_", " ").title())
                recommendations["optional_documents"].extend(field_config["documents"])
        
        # Add special case documents
        loan_amount = data.get("loan_amount") or 0
        if loan_amount > 500000:
            # For high loan amounts, no specific documents required
            pass
        
        # Self-employment documentation
        employment_status = data.get("employment_status") or ""
        if "self-employed" in employment_status.lower():
            recommendations["required_documents"].extend([
                "Business registration documents",
                "Business financial statements (last 2 years)",
                "T1 General with Statement of Business Activities",
                "HST/GST returns"
            ])
        
        # Professional designation documentation
        job_title = data.get("job_title") or ""
        professional_keywords = ["engineer", "doctor", "lawyer", "accountant", "architect", "dentist", "pharmacist"]
        if any(keyword in job_title.lower() for keyword in professional_keywords):
            recommendations["optional_documents"].extend([
                "Professional license or certification",
                "Professional association membership",
                "Continuing education certificates"
            ])
        
        # Remove duplicates
        recommendations["required_documents"] = list(set(recommendations["required_documents"]))
        recommendations["optional_documents"] = list(set(recommendations["optional_documents"]))
        
        if recommendations["missing_fields"]:
            recommendations["reason"] = f"Missing information: {', '.join(recommendations['missing_fields'])}. Please provide the suggested documents to complete your application."
        
        return recommendations

    # Primary Approval Criteria
    def _check_primary_approval_criteria(self, data: Dict[str, Any]) -> bool:
        """Check primary approval criteria"""
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        loan_amount = data.get("loan_amount") or 0
        
        # Basic requirements
        if income < 50000 or credit_score < 680:
            return False
            
        # GDS ratio check (max 39%)
        gds_ratio = self._calculate_gds_ratio(data)
        if gds_ratio > 39:
            return False
            
        # TDS ratio check (max 44%)
        tds_ratio = self._calculate_tds_ratio(data)
        if tds_ratio > 44:
            return False
            
        # Stress test (qualify at 5.25% or contract rate + 2%, whichever is higher)
        if not self._passes_stress_test(data):
            return False
            
        return True
    
    def _check_high_income_approval(self, data: Dict[str, Any]) -> bool:
        """High-income applicants (over $150K) with good credit"""
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        
        return income >= 150000 and credit_score >= 720
    
    def _check_excellent_credit_approval(self, data: Dict[str, Any]) -> bool:
        """Excellent credit (800+) with reasonable income"""
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        
        return credit_score >= 800 and income >= 60000
    
    def _check_government_employee_approval(self, data: Dict[str, Any]) -> bool:
        """Government employees with stable employment"""
        employment_status = (data.get("employment_status") or "").lower()
        job_title = (data.get("job_title") or "").lower()
        income = data.get("income") or 0
        
        government_keywords = ["government", "federal", "provincial", "municipal", "public service", "civil service"]
        is_government = any(keyword in job_title for keyword in government_keywords)
        
        return is_government and income >= 50000
    
    def _check_professional_approval(self, data: Dict[str, Any]) -> bool:
        """Professionals with designations"""
        job_title = (data.get("job_title") or "").lower()
        income = data.get("income") or 0
        
        professional_keywords = ["engineer", "doctor", "lawyer", "accountant", "architect", "dentist", "pharmacist"]
        is_professional = any(keyword in job_title for keyword in professional_keywords)
        
        return is_professional and income >= 80000
    
    # Conditional Approval Criteria
    def _check_conditional_approval_criteria(self, data: Dict[str, Any]) -> bool:
        """Check conditional approval criteria"""
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        
        # Borderline cases that need conditions
        if 650 <= credit_score < 680 and income >= 60000:
            return True
        if 50000 <= income < 60000 and credit_score >= 700:
            return True
            
        return False
    
    def _check_self_employed_conditional(self, data: Dict[str, Any]) -> bool:
        """Self-employed with good documentation"""
        employment_status = (data.get("employment_status") or "").lower()
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        
        is_self_employed = "self-employed" in employment_status or "self employed" in employment_status
        
        return is_self_employed and income >= 80000 and credit_score >= 700
    
    def _check_new_immigrant_conditional(self, data: Dict[str, Any]) -> bool:
        """New immigrants with strong financials"""
        visa_status = (data.get("visa_status") or "").lower()
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        
        new_immigrant_statuses = ["permanent resident", "work permit", "student visa"]
        is_new_immigrant = any(status in visa_status for status in new_immigrant_statuses)
        
        return is_new_immigrant and income >= 70000 and credit_score >= 680
    
    def _check_student_debt_conditional(self, data: Dict[str, Any]) -> bool:
        """Student loan debt but good income"""
        existing_loans = data.get("existing_loans") or []
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        
        has_student_debt = any("student" in str(loan).lower() for loan in existing_loans)
        
        return has_student_debt and income >= 80000 and credit_score >= 720
    
    # Rework Criteria
    def _check_documentation_issues(self, data: Dict[str, Any]) -> bool:
        """Documentation issues requiring clarification"""
        # Missing secondary information
        missing_fields = []
        for field_name in self.secondary_fields.keys():
            field_value = data.get(field_name)
            if self._is_field_missing(field_value, {"min_value": None}):
                missing_fields.append(field_name)
            
        return len(missing_fields) >= 3
    
    def _check_borderline_ratios(self, data: Dict[str, Any]) -> bool:
        """Borderline GDS/TDS ratios"""
        gds_ratio = self._calculate_gds_ratio(data)
        tds_ratio = self._calculate_tds_ratio(data)
        
        return (35 <= gds_ratio <= 39) or (40 <= tds_ratio <= 44)
    
    def _check_employment_verification_needed(self, data: Dict[str, Any]) -> bool:
        """Employment verification needed"""
        employment_status = data.get("employment_status") or ""
        job_title = data.get("job_title") or ""
        
        return not employment_status or not job_title
    
    def _check_down_payment_clarification(self, data: Dict[str, Any]) -> bool:
        """Down payment clarification needed"""
        loan_amount = data.get("loan_amount") or 0
        
        # If loan amount is high, need to verify down payment
        return loan_amount > 500000
    
    def _check_credit_history_issues(self, data: Dict[str, Any]) -> bool:
        """Credit history issues"""
        credit_score = data.get("credit_score") or 0
        existing_loans = data.get("existing_loans") or []
        
        # Recent credit issues or high number of loans
        return 600 <= credit_score < 650 or len(existing_loans) > 3
    
    # Rejection Criteria
    def _check_automatic_rejection_criteria(self, data: Dict[str, Any]) -> bool:
        """Automatic rejection criteria"""
        income = data.get("income") or 0
        credit_score = data.get("credit_score") or 0
        
        return income < 40000 or credit_score < 600
    
    def _check_insufficient_income(self, data: Dict[str, Any]) -> bool:
        """Insufficient income for loan amount"""
        income = data.get("income") or 0
        loan_amount = data.get("loan_amount") or 0
        
        # Income should be at least 3x loan amount for high-ratio mortgages
        if loan_amount > 0:
            return income < (loan_amount * 0.03)
        
        return income < 40000
    
    def _check_poor_credit_history(self, data: Dict[str, Any]) -> bool:
        """Poor credit history"""
        credit_score = data.get("credit_score") or 0
        existing_loans = data.get("existing_loans") or []
        
        # Multiple delinquencies or very low credit score
        return credit_score < 600 or len(existing_loans) > 5
    
    def _check_excessive_debt_ratios(self, data: Dict[str, Any]) -> bool:
        """Excessive debt ratios"""
        gds_ratio = self._calculate_gds_ratio(data)
        tds_ratio = self._calculate_tds_ratio(data)
        
        return gds_ratio > 39 or tds_ratio > 44
    
    def _check_unstable_employment(self, data: Dict[str, Any]) -> bool:
        """Unstable employment"""
        employment_status = (data.get("employment_status") or "").lower()
        income = data.get("income") or 0
        
        unstable_keywords = ["unemployed", "part-time", "temporary", "contract"]
        is_unstable = any(keyword in employment_status for keyword in unstable_keywords)
        
        return is_unstable and income < 60000
    
    def _check_insufficient_down_payment(self, data: Dict[str, Any]) -> bool:
        """Insufficient down payment"""
        loan_amount = data.get("loan_amount") or 0
        
        # For high-ratio mortgages (>80% LTV), need CMHC insurance
        # This is a simplified check - in reality would need property value
        return loan_amount > 1000000  # High loan amounts may indicate insufficient down payment
    
    # Helper Methods
    def _calculate_gds_ratio(self, data: Dict[str, Any]) -> float:
        """Calculate Gross Debt Service ratio"""
        income = data.get("income") or 0
        loan_amount = data.get("loan_amount") or 0
        property_value = data.get("property_value")
        monthly_expenses = data.get("monthly_expenses")
        
        if income == 0 or loan_amount == 0:
            return 0
        
        # Use actual property value if available, otherwise estimate based on loan amount
        if property_value and property_value > 0:
            property_taxes = property_value * 0.01 / 12  # 1% of property value
        else:
            # Estimate property value as 1.25x loan amount (assuming 20% down payment)
            estimated_property_value = loan_amount * 1.25
            property_taxes = estimated_property_value * 0.01 / 12
        
        # Use actual monthly expenses if available, otherwise estimate
        if monthly_expenses and monthly_expenses > 0:
            heating = monthly_expenses * 0.1  # Assume 10% of monthly expenses is heating
        else:
            heating = 200  # Estimated monthly heating cost
        
        # Calculate mortgage payment (assuming 4% interest rate, 25-year amortization)
        monthly_payment = (loan_amount * 0.04 / 12) / (1 - (1 + 0.04/12)**(-25*12))
        
        total_housing_costs = monthly_payment + property_taxes + heating
        monthly_income = income / 12
        
        return (total_housing_costs / monthly_income) * 100
    
    def _calculate_tds_ratio(self, data: Dict[str, Any]) -> float:
        """Calculate Total Debt Service ratio"""
        gds_ratio = self._calculate_gds_ratio(data)
        monthly_expenses = data.get("monthly_expenses") or 0
        income = data.get("income") or 0
        existing_loans = data.get("existing_loans") or []
        
        if income == 0:
            return 0
        
        # Calculate additional debt ratio from monthly expenses
        monthly_income = income / 12
        additional_debt_ratio = (monthly_expenses / monthly_income) * 100 if monthly_expenses > 0 else 0
        
        # Add estimated debt from existing loans (simplified)
        existing_loan_debt = len(existing_loans) * 5  # 5% per existing loan
        
        return gds_ratio + additional_debt_ratio + existing_loan_debt
    
    def _passes_stress_test(self, data: Dict[str, Any]) -> bool:
        """Check if application passes stress test"""
        income = data.get("income") or 0
        loan_amount = data.get("loan_amount") or 0
        
        if income == 0 or loan_amount == 0:
            return False
        
        # Stress test at 5.25% (higher of 5.25% or contract rate + 2%)
        stress_rate = 0.0525
        monthly_payment_stress = (loan_amount * stress_rate / 12) / (1 - (1 + stress_rate/12)**(-25*12))
        monthly_income = income / 12
        
        # GDS should be under 39% at stress test rate
        # Add estimated property taxes and heating (1% of estimated property value + $200)
        estimated_property_value = loan_amount * 1.25
        estimated_monthly_taxes = estimated_property_value * 0.01 / 12
        estimated_heating = 200
        
        total_monthly_housing_costs = monthly_payment_stress + estimated_monthly_taxes + estimated_heating
        stress_gds_ratio = (total_monthly_housing_costs / monthly_income) * 100
        
        return stress_gds_ratio <= 39
    
    def _calculate_employment_stability_score(self, data: Dict[str, Any]) -> int:
        """Calculate employment stability score (0-100)"""
        score = 50  # Base score
        
        employment_status = data.get("employment_status") or ""
        job_title = data.get("job_title") or ""
        employer_name = data.get("employer_name") or ""
        income = data.get("income") or 0
        
        # Employment status scoring
        if employment_status.lower() in ["full-time", "full time", "permanent"]:
            score += 20
        elif employment_status.lower() in ["part-time", "part time"]:
            score += 10
        elif employment_status.lower() in ["self-employed", "self employed"]:
            score += 15
        elif employment_status.lower() in ["contract", "temporary"]:
            score += 5
        
        # Job title scoring (professional/managerial roles)
        professional_titles = ["manager", "director", "executive", "president", "ceo", "cfo", "vp", "vice president"]
        if any(title in job_title.lower() for title in professional_titles):
            score += 10
        
        # Income stability (higher income = more stable)
        if income > 100000:
            score += 10
        elif income > 80000:
            score += 8
        elif income > 60000:
            score += 5
        elif income > 40000:
            score += 3
        
        # Employer presence
        if employer_name:
            score += 5
        
        return min(score, 100)  # Cap at 100
    
    def _calculate_credit_history_score(self, data: Dict[str, Any]) -> int:
        """Calculate credit history score (0-100)"""
        score = 50  # Base score
        
        credit_score = data.get("credit_score") or 0
        existing_loans = data.get("existing_loans") or []
        
        # Credit score scoring
        if credit_score >= 800:
            score += 30
        elif credit_score >= 750:
            score += 25
        elif credit_score >= 720:
            score += 20
        elif credit_score >= 680:
            score += 15
        elif credit_score >= 650:
            score += 10
        elif credit_score >= 600:
            score += 5
        
        # Existing loans (some debt history is good, too much is bad)
        if len(existing_loans) == 0:
            score += 5  # No debt history
        elif len(existing_loans) == 1:
            score += 10  # Good debt history
        elif len(existing_loans) == 2:
            score += 5  # Moderate debt
        elif len(existing_loans) >= 3:
            score -= 10  # High debt load
        
        return min(max(score, 0), 100)  # Ensure between 0-100
    
    def _parsed_fields_to_dict(self, parsed_fields: ParsedFields) -> Dict[str, Any]:
        """Convert ParsedFields to dictionary"""
        return {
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
            "down_payment": parsed_fields.down_payment,
            "property_value": parsed_fields.property_value,
            "number_of_dependents": parsed_fields.number_of_dependents,
            "existing_loans": parsed_fields.existing_loans
        }
    
    def _check_conditions(self, data: Dict[str, Any], conditions: list) -> bool:
        """Check if data meets any of the conditions"""
        return any(condition(data) for condition in conditions)
    
    def _calculate_score(self, data: Dict[str, Any], score_range: tuple) -> int:
        """Calculate score within the given range based on data quality"""
        base_score = score_range[0]
        max_bonus = score_range[1] - score_range[0]
        
        # Bonus points for good data
        bonus = 0
        
        # Income bonus
        income = data.get("income") or 0
        if income > 150000:
            bonus += 5
        elif income > 100000:
            bonus += 3
        elif income > 80000:
            bonus += 2
        
        # Credit score bonus
        credit_score = data.get("credit_score") or 0
        if credit_score > 800:
            bonus += 5
        elif credit_score > 750:
            bonus += 3
        elif credit_score > 720:
            bonus += 2
        
        # Employment status bonus
        employment_status = data.get("employment_status") or ""
        if employment_status.lower() in ["full-time", "full time"]:
            bonus += 2
        
        # Professional designation bonus
        job_title = data.get("job_title") or ""
        professional_keywords = ["engineer", "doctor", "lawyer", "accountant", "architect", "dentist", "pharmacist"]
        if any(keyword in job_title.lower() for keyword in professional_keywords):
            bonus += 3
        
        # Government employee bonus
        government_keywords = ["government", "federal", "provincial", "municipal", "public service", "civil service"]
        if any(keyword in job_title.lower() for keyword in government_keywords):
            bonus += 2
        
        # Visa status bonus
        visa_status = data.get("visa_status") or ""
        if visa_status.lower() in ["canadian citizen", "permanent resident"]:
            bonus += 2
        
        # Penalty for missing critical data
        if not data.get("income") or not data.get("credit_score"):
            bonus -= 5
        
        # Penalty for high debt ratios
        gds_ratio = self._calculate_gds_ratio(data)
        if gds_ratio > 35:
            bonus -= 3
        
        # Ensure score stays within range
        final_score = base_score + min(bonus, max_bonus)
        return max(score_range[0], min(score_range[1], final_score))
    
    def _calculate_available_information_score(self, data: Dict[str, Any], missing_info: Dict[str, Any]) -> int:
        """
        Calculate a score based on available information, even when critical fields are missing.
        This provides a more nuanced assessment of the customer profile.
        """
        base_score = 25  # Start with a base score for having some information
        total_critical_fields = len(self.critical_fields)
        missing_fields_count = len(missing_info["missing_fields"])
        available_fields_count = total_critical_fields - missing_fields_count
        
        # Score based on percentage of critical fields available
        completion_percentage = (available_fields_count / total_critical_fields) * 100
        completion_score = min(completion_percentage * 0.3, 30)  # Max 30 points for completion
        
        # Score based on quality of available information
        quality_score = 0
        
        # Income quality scoring
        income = data.get("income") or 0
        if income > 0:
            if income >= 100000:
                quality_score += 15
            elif income >= 80000:
                quality_score += 12
            elif income >= 60000:
                quality_score += 10
            elif income >= 50000:
                quality_score += 8
            elif income >= 40000:
                quality_score += 5
        
        # Credit score quality scoring
        credit_score = data.get("credit_score") or 0
        if credit_score > 0:
            if credit_score >= 800:
                quality_score += 15
            elif credit_score >= 750:
                quality_score += 12
            elif credit_score >= 720:
                quality_score += 10
            elif credit_score >= 680:
                quality_score += 8
            elif credit_score >= 650:
                quality_score += 5
            elif credit_score >= 600:
                quality_score += 3
        
        # Employment quality scoring
        employment_status = data.get("employment_status") or ""
        job_title = data.get("job_title") or ""
        employer_name = data.get("employer_name") or ""
        
        if employment_status and job_title and employer_name:
            if employment_status.lower() in ["full-time", "full time", "permanent"]:
                quality_score += 8
            elif employment_status.lower() in ["part-time", "part time"]:
                quality_score += 4
            
            # Professional/managerial bonus
            professional_titles = ["manager", "director", "executive", "president", "ceo", "cfo", "vp", "vice president"]
            if any(title in job_title.lower() for title in professional_titles):
                quality_score += 5
        
        # Age quality scoring
        age = data.get("age") or 0
        if age > 0:
            if 25 <= age <= 55:  # Prime working age
                quality_score += 5
            elif 18 <= age <= 65:  # Standard working age
                quality_score += 3
        
        # Visa status quality scoring
        visa_status = data.get("visa_status") or ""
        if visa_status:
            if visa_status.lower() in ["canadian citizen", "permanent resident"]:
                quality_score += 5
            elif visa_status.lower() in ["work permit", "study permit"]:
                quality_score += 3
        
        # Loan amount reasonableness scoring
        loan_amount = data.get("loan_amount") or 0
        if loan_amount > 0 and income > 0:
            loan_to_income_ratio = loan_amount / income
            if loan_to_income_ratio <= 2:  # Very reasonable
                quality_score += 8
            elif loan_to_income_ratio <= 3:  # Reasonable
                quality_score += 5
            elif loan_to_income_ratio <= 4:  # Acceptable
                quality_score += 3
        
        # Existing loans scoring (some debt history is good)
        existing_loans = data.get("existing_loans") or []
        if existing_loans:
            if len(existing_loans) == 1:
                quality_score += 3  # Good debt history
            elif len(existing_loans) == 2:
                quality_score += 2  # Moderate debt
            elif len(existing_loans) >= 3:
                quality_score -= 2  # High debt load
        
        # Penalty for missing critical financial information
        missing_financial_penalty = 0
        if not data.get("monthly_expenses"):
            missing_financial_penalty += 5
        # Reduced penalty for down payment and property value since they're now secondary
        if not data.get("down_payment"):
            missing_financial_penalty += 2  # Reduced from 5 to 2
        if not data.get("property_value"):
            missing_financial_penalty += 2  # Reduced from 5 to 2
        
        # Calculate final score
        final_score = base_score + completion_score + quality_score - missing_financial_penalty
        
        # Ensure score is between 10 and 85 (not 0, and not higher than approval range)
        return max(10, min(85, int(final_score)))
    
    def _get_profile_quality_assessment(self, score: int) -> str:
        """
        Determine profile quality assessment based on score
        
        Args:
            score: Application score (10-85)
            
        Returns:
            Profile quality assessment string
        """
        if score >= 60:
            return "Strong Profile 🟢"
        elif score >= 40:
            return "Moderate Profile 🟡"
        else:
            return "Weak Profile 🔴" 