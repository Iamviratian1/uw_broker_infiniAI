# AI-Powered Loan Underwriting API

A modular FastAPI backend with agent-based architecture for AI-powered loan underwriting. The system uses OpenAI's GPT for intelligent document parsing and applies configurable underwriting rules to make loan decisions.

## 🏗️ Architecture

The system is built with a modular agent-based architecture:

### 📂 DocumentUploadAgent
- Handles multiple file uploads (PDF, DOCX, PNG/JPG)
- Validates file types and saves to `uploads/` folder
- Returns list of file paths

### 🧾 TextExtractorAgent
- Extracts text from various file formats:
  - **PDF**: Uses PyMuPDF and pdfplumber
  - **DOCX**: Uses python-docx
  - **Images**: Uses pytesseract OCR
- Combines all extracted text into a single string

### 🔍 LLMParserAgent
- Uses OpenAI GPT API for intelligent parsing
- Extracts structured fields with confidence scores
- Returns JSON with all applicant information

### ⚖️ RulesEvaluatorAgent
- Applies configurable underwriting rules
- Evaluates applications against criteria
- Returns decisions with scores and reasons

### 🧠 WorkflowOrchestrator
- Coordinates all agents in sequence
- Manages database operations
- Returns comprehensive results

## 🚀 Features

- **Multi-format Document Support**: PDF, DOCX, JPG, PNG
- **AI-Powered Parsing**: OpenAI GPT integration for intelligent text extraction
- **OCR Capabilities**: Text extraction from images and screenshots
- **Configurable Rules**: Flexible underwriting criteria
- **Confidence Scoring**: AI confidence levels for each extracted field
- **PostgreSQL Database**: Robust data storage with SQLAlchemy
- **Modular Architecture**: Easy to extend and maintain

## 📋 Extracted Fields

The system extracts the following information:

### Personal Information
- `full_name`: Applicant's full name
- `age`: Applicant's age
- `visa_status`: Immigration/citizenship status
- `marital_status`: Marital status

### Financial Information
- `income`: Annual income
- `credit_score`: Credit score
- `loan_amount`: Requested loan amount
- `loan_type`: Type of loan
- `monthly_expenses`: Monthly expenses
- `existing_loans`: List of existing loans

### Employment Information
- `employment_status`: Employment status
- `job_title`: Job title/position
- `employer_name`: Employer/company name

### Additional Information
- `number_of_dependents`: Number of dependents

## 🛠️ Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Tesseract OCR (for image processing)

**Windows:**
```bash
# Download and install from: https://github.com/UB-Mannheim/tesseract/wiki
# Add to PATH or set TESSERACT_CMD in .env
```

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

### 3. Database Setup

#### Option A: Local SQLite (Default)
The application uses SQLite by default for simplicity. No additional setup required.

#### Option B: Supabase (Recommended for Production)
For production use, you can connect to Supabase (PostgreSQL):

1. **Create a Supabase Project**:
   - Go to [supabase.com](https://supabase.com)
   - Create a new project
   - Note your project URL and database password

2. **Get Database Connection String**:
   - In your Supabase dashboard, go to Settings → Database
   - Copy the connection string (URI format)

3. **Configure Environment**:
   ```bash
   # Copy the example environment file
   cp env_supabase_example.txt .env
   ```

   Edit `.env` file:
   ```env
   USE_SUPABASE=true
   SUPABASE_URL=https://your-project-id.supabase.co
   SUPABASE_KEY=your-supabase-anon-key
   SUPABASE_DB_URL=postgresql://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT-ID].supabase.co:5432/postgres
   OPENAI_API_KEY=your-openai-api-key
   ```

4. **Test Connection**:
   ```bash
   python setup_supabase.py test
   ```

5. **Create Tables**:
   ```bash
   python setup_supabase.py create-table
   ```

6. **Migrate Data (Optional)**:
   ```bash
   python setup_supabase.py migrate
   ```

### 4. Environment Configuration

Update the `.env` file with your credentials:
```
DATABASE_URL=postgresql://username:password@localhost/loan_underwriting
OPENAI_API_KEY=your_openai_api_key_here
```

### 5. Run the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📡 API Endpoints

### POST /upload-documents

Upload multiple documents for AI-powered underwriting analysis.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Multiple file uploads (PDF, DOCX, JPG, PNG)

**Response:**
```json
{
  "application_id": 1,
  "extracted_fields": {
    "full_name": "John Smith",
    "income": 75000.0,
    "credit_score": 720,
    "visa_status": "US Citizen",
    "marital_status": "Single",
    "loan_amount": 300000.0,
    "loan_type": "Mortgage",
    "employment_status": "Full-time",
    "job_title": "Software Engineer",
    "employer_name": "Tech Corp",
    "age": 35,
    "monthly_expenses": 2500.0,
    "number_of_dependents": 2,
    "existing_loans": ["Car loan: $15,000", "Student loan: $25,000"]
  },
  "decision": {
    "status": "approved",
    "score": 87,
    "reason": "Application approved: Income $75,000.00, Credit score 720, Visa status: US Citizen. Meets all approval criteria."
  },
  "confidence_scores": {
    "full_name": true,
    "income": true,
    "credit_score": true,
    "visa_status": true,
    "marital_status": true,
    "loan_amount": true,
    "loan_type": true,
    "employment_status": true,
    "job_title": true,
    "employer_name": true,
    "age": true,
    "monthly_expenses": false,
    "number_of_dependents": true,
    "existing_loans": true
  },
  "message": "Application processed successfully. Decision: approved"
}
```

### GET /health

Health check endpoint.

### GET /applications/{application_id}

Retrieve application details by ID.

### GET /applications

List all applications with pagination.

## 🎯 Underwriting Rules

The system applies the following rules:

### Approved (Score: 85-95)
- Income ≥ $60,000 AND Credit score ≥ 700
- Bonus points for:
  - Income > $100,000 (+3 points)
  - Credit score > 750 (+3 points)
  - Full-time employment (+1 point)
  - US Citizen/Permanent Resident (+1 point)

### Rework (Score: 65-75)
- Credit score 600-699 OR Visa status = "Work Permit"
- Penalties for:
  - Credit score < 650 (-5 points)
  - Income < $50,000 (-3 points)
  - High debt-to-income ratio (-5 points)

### Rejected (Score: 35-55)
- Credit score < 600 OR Income < $30,000
- Additional penalties for:
  - Credit score < 550 (-5 points)
  - Income < $25,000 (-5 points)
  - Missing critical data (-5 points)

## 🧪 Testing

### Using curl:

```bash
curl -X POST "http://localhost:8000/upload-documents" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@application.pdf" \
  -F "files=@screenshot.png" \
  -F "files=@employment.docx"
```

### Using Python requests:

```python
import requests

files = [
    ('files', open('application.pdf', 'rb')),
    ('files', open('screenshot.png', 'rb')),
    ('files', open('employment.docx', 'rb'))
]

response = requests.post(
    "http://localhost:8000/upload-documents",
    files=files
)

print(response.json())
```

## 🗄️ Database Schema

The `applications` table contains:
- `id`: Primary key
- `full_name`: Applicant's full name
- `income`: Annual income
- `credit_score`: Credit score
- `visa_status`: Immigration status
- `marital_status`: Marital status
- `loan_amount`: Requested loan amount
- `loan_type`: Type of loan
- `employment_status`: Employment status
- `job_title`: Job title
- `employer_name`: Employer name
- `age`: Applicant's age
- `monthly_expenses`: Monthly expenses
- `number_of_dependents`: Number of dependents
- `existing_loans`: JSON string of existing loans
- `document_names`: JSON string of document types
- `decision`: Application status (pending, approved, rework, rejected)
- `score`: Decision score
- `reason`: Reason for decision
- `raw_text`: Combined extracted text
- `confidence_scores`: JSON string of field confidence
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

## 📚 API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🔧 Configuration

### Environment Variables

- `DATABASE_URL`: PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key for GPT integration
- `TESSERACT_CMD`: Custom Tesseract path (optional)

### Customizing Rules

Edit `app/agents/rules_evaluator_agent.py` to modify underwriting rules and scoring logic.

### Customizing LLM Prompts

Edit `app/agents/llm_parser_agent.py` to modify the GPT prompts for different parsing requirements.

## 🚨 Error Handling

The system includes comprehensive error handling:
- File type validation
- OpenAI API error handling
- Database connection issues
- OCR processing failures
- Automatic cleanup of uploaded files

## 📈 Performance Considerations

- Files are processed sequentially to avoid memory issues
- Unique filenames prevent conflicts
- Automatic cleanup of temporary files
- Database transactions ensure data consistency
- OpenAI API rate limiting considerations

## 🔒 Security

- File type validation
- Secure file handling
- Environment variable configuration
- Database connection security
- Input validation and sanitization 