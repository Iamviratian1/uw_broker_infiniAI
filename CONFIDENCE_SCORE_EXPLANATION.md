# Confidence Score Calculation - AI-Powered Loan Underwriting System

## 🎯 Overview

Confidence scores indicate how certain the AI is about the accuracy of each extracted field. This is crucial for determining data quality and identifying areas that need additional documentation.

---

## 🔄 How Confidence Scores Are Calculated

### **Step 1: AI Prompt Instructions**

The system sends specific instructions to OpenAI GPT-4 about confidence scoring:

```python
CONFIDENCE SCORING RULES:
- Set confidence to "true" if the field is clearly and explicitly stated in the document
- Set confidence to "false" if the field is missing, unclear, or marked as "unknown"
- For numeric fields, be confident if the number is clearly stated
- For text fields, be confident if the exact wording is found
```

### **Step 2: AI Response Structure**

The AI returns a JSON response with both field values and confidence scores:

```json
{
  "full_name": "John Smith",
  "income": 75000,
  "credit_score": 720,
  "employment_status": "unknown",
  "confidence_scores": {
    "full_name": true,
    "income": true,
    "credit_score": true,
    "employment_status": false
  }
}
```

### **Step 3: Confidence Score Processing**

The system processes confidence scores using this logic:

```python
def get_confidence(field_name, field_value):
    # If confidence score is explicitly provided by AI, use it
    if field_name in confidence_scores:
        return confidence_scores[field_name]
    
    # Otherwise, determine confidence based on field value
    if field_value is None or field_value in ["unknown", "null", ""]:
        return False
    return True
```

---

## 📊 Confidence Score Logic

### **True (Confident) Conditions:**

1. **Field is explicitly stated** in the document
2. **Clear and unambiguous** information
3. **Complete data** (not partial or unclear)
4. **Proper format** (numbers for numeric fields, text for text fields)

### **False (Not Confident) Conditions:**

1. **Field is missing** from documents
2. **Field is unclear** or ambiguous
3. **Field is marked as "unknown"**
4. **Incomplete information** (partial data)
5. **Inconsistent data** across documents

---

## 🎯 Field-Specific Confidence Examples

### **Personal Information Fields**

#### **Full Name**
```json
// Confident (True)
"full_name": "Alice Johnson",
"confidence_scores": {"full_name": true}

// Not Confident (False)
"full_name": "unknown",
"confidence_scores": {"full_name": false}
```

#### **Age**
```json
// Confident (True)
"age": 35,
"confidence_scores": {"age": true}

// Not Confident (False)
"age": "unknown",
"confidence_scores": {"age": false}
```

### **Financial Information Fields**

#### **Income**
```json
// Confident (True)
"income": 75000,
"confidence_scores": {"income": true}

// Not Confident (False)
"income": "unknown",
"confidence_scores": {"income": false}
```

#### **Credit Score**
```json
// Confident (True)
"credit_score": 720,
"confidence_scores": {"credit_score": true}

// Not Confident (False)
"credit_score": "unknown",
"confidence_scores": {"credit_score": false}
```

### **Employment Information Fields**

#### **Employment Status**
```json
// Confident (True)
"employment_status": "Full-time",
"confidence_scores": {"employment_status": true}

// Not Confident (False)
"employment_status": "unknown",
"confidence_scores": {"employment_status": false}
```

#### **Job Title**
```json
// Confident (True)
"job_title": "Marketing Manager",
"confidence_scores": {"job_title": true}

// Not Confident (False)
"job_title": "unknown",
"confidence_scores": {"job_title": false}
```

### **Loan Information Fields**

#### **Loan Amount**
```json
// Confident (True)
"loan_amount": 250000,
"confidence_scores": {"loan_amount": true}

// Not Confident (False)
"loan_amount": "unknown",
"confidence_scores": {"loan_amount": false}
```

#### **Existing Loans**
```json
// Confident (True)
"existing_loans": ["Car loan: $15,000", "Student loan: $25,000"],
"confidence_scores": {"existing_loans": true}

// Not Confident (False)
"existing_loans": [],
"confidence_scores": {"existing_loans": false}
```

---

## 📈 Overall Confidence Calculation

### **Dashboard Confidence Score**

The system calculates an overall confidence percentage for the entire application:

```python
# Calculate overall confidence
if confidence_scores:
    confident_fields = sum(1 for score in confidence_scores.values() if score)
    total_fields = len(confidence_scores)
    overall_confidence = (confident_fields / total_fields) * 100 if total_fields > 0 else 0
else:
    overall_confidence = 0
```

### **Risk Assessment Based on Confidence**

```python
"risk_assessment": "Low Risk" if overall_confidence > 80 else "Medium Risk" if overall_confidence > 60 else "High Risk"
```

- **Low Risk**: >80% confidence (most fields are reliable)
- **Medium Risk**: 60-80% confidence (some fields need verification)
- **High Risk**: <60% confidence (many fields need additional documentation)

---

## 🔍 Real-World Examples

### **Example 1: High Confidence Application**

**Documents**: Complete T4 slip, employment letter, credit report

```json
{
  "full_name": "Sarah Wilson",
  "income": 85000,
  "credit_score": 780,
  "employment_status": "Full-time",
  "job_title": "Software Engineer",
  "confidence_scores": {
    "full_name": true,
    "income": true,
    "credit_score": true,
    "employment_status": true,
    "job_title": true
  }
}
```

**Overall Confidence**: 100% (5/5 fields confident)
**Risk Assessment**: Low Risk

### **Example 2: Medium Confidence Application**

**Documents**: Partial T4 slip, missing employment letter

```json
{
  "full_name": "Mike Brown",
  "income": 65000,
  "credit_score": 720,
  "employment_status": "unknown",
  "job_title": "unknown",
  "confidence_scores": {
    "full_name": true,
    "income": true,
    "credit_score": true,
    "employment_status": false,
    "job_title": false
  }
}
```

**Overall Confidence**: 60% (3/5 fields confident)
**Risk Assessment**: Medium Risk

### **Example 3: Low Confidence Application**

**Documents**: Poor quality documents, missing critical information

```json
{
  "full_name": "unknown",
  "income": "unknown",
  "credit_score": "unknown",
  "employment_status": "unknown",
  "job_title": "unknown",
  "confidence_scores": {
    "full_name": false,
    "income": false,
    "credit_score": false,
    "employment_status": false,
    "job_title": false
  }
}
```

**Overall Confidence**: 0% (0/5 fields confident)
**Risk Assessment**: High Risk

---

## 🎯 How Confidence Scores Are Used

### **1. Decision Making**
- **High Confidence**: System can make reliable decisions
- **Low Confidence**: System requests additional documents

### **2. Document Requirements**
- Fields with `false` confidence trigger document requests
- System suggests specific documents for missing information

### **3. Dashboard Analytics**
- Overall confidence percentage displayed
- Risk assessment based on confidence levels
- Field-by-field confidence breakdown

### **4. Quality Assurance**
- Identify data quality issues
- Track extraction accuracy
- Improve AI prompts based on confidence patterns

---

## 🔧 Technical Implementation

### **Database Storage**
```python
# Confidence scores stored as JSON string in database
confidence_scores_json = json.dumps(parsed_fields.is_confident)
```

### **API Response**
```python
# Included in API responses
"confidence_scores": {
    "full_name": true,
    "income": true,
    "credit_score": false,
    # ... other fields
}
```

### **Frontend Display**
- Green checkmarks for confident fields
- Red X marks for non-confident fields
- Overall confidence percentage
- Risk assessment indicator

---

## 📊 Confidence Score Benefits

### **For Users**
- ✅ **Transparency**: Know which information is reliable
- ✅ **Guidance**: Clear indication of what documents are needed
- ✅ **Trust**: Understand AI's confidence in extracted data

### **For Administrators**
- ✅ **Quality Control**: Monitor data extraction accuracy
- ✅ **Risk Assessment**: Identify applications needing attention
- ✅ **Process Improvement**: Track confidence trends over time

### **For the System**
- ✅ **Reliability**: Make decisions based on confident data
- ✅ **Efficiency**: Focus on fields needing verification
- ✅ **Accuracy**: Reduce errors from uncertain data

---

## 🚀 Best Practices

### **For High Confidence Scores**
1. **Clear Documents**: Use high-quality, well-formatted documents
2. **Complete Information**: Include all required fields
3. **Consistent Data**: Ensure information matches across documents
4. **Proper Format**: Use standard formats for dates, numbers, etc.

### **For System Improvement**
1. **Monitor Patterns**: Track which fields commonly have low confidence
2. **Update Prompts**: Refine AI instructions based on results
3. **Document Guidelines**: Provide clear document requirements to users
4. **Quality Checks**: Implement validation for extracted data

Confidence scores provide a crucial layer of transparency and reliability in the AI-powered loan underwriting process, ensuring that decisions are based on high-quality, verified information! 🎯 