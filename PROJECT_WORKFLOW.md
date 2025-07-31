# AI-Powered Loan Underwriting System - Complete Workflow

## 🎯 System Overview

This is an AI-powered loan underwriting system that processes mortgage applications using document analysis, AI extraction, and Canadian mortgage underwriting rules. The system provides both a user-facing interface and an administrative dashboard.

---

## 🔄 Complete Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACE LAYER                                  │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   Landing Page  │    │  New Application│    │Returning User   │            │
│  │   (index.html)  │───▶│   Interface     │    │   Interface     │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│           │                       │                       │                    │
│           │                       ▼                       ▼                    │
│           │              ┌─────────────────┐    ┌─────────────────┐            │
│           │              │ Document Upload │    │ Application ID  │            │
│           │              │   & Processing  │    │   Check Status  │            │
│           │              └─────────────────┘    └─────────────────┘            │
│           │                       │                       │                    │
└───────────┼───────────────────────┼───────────────────────┼────────────────────┘
            │                       │                       │
            ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           API LAYER (FastAPI)                                   │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │ POST /upload-   │    │ GET /application│    │ GET /dashboard/ │            │
│  │ documents       │    │ -status/{id}    │    │ stats           │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│           │                       │                       │                    │
│           │                       │                       │                    │
└───────────┼───────────────────────┼───────────────────────┼────────────────────┘
            │                       │                       │
            ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        WORKFLOW ORCHESTRATOR                                    │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┐ │
│  │                    process_application()                                    │ │
│  │                                                                             │ │
│  │  1. Document Upload Agent                                                  │ │
│  │  2. Text Extractor Agent                                                   │ │
│  │  3. LLM Parser Agent                                                       │ │
│  │  4. Rules Evaluator Agent                                                  │ │
│  │  5. Database Storage                                                       │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           AGENT LAYER                                           │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │ Document Upload │    │ Text Extractor  │    │ LLM Parser      │            │
│  │     Agent       │───▶│     Agent       │───▶│     Agent       │            │
│  │                 │    │                 │    │                 │            │
│  │ • File validation│    │ • PDF parsing   │    │ • OpenAI GPT-4  │            │
│  │ • Secure storage│    │ • DOCX parsing  │    │ • Field extraction│           │
│  │ • File cleanup  │    │ • OCR (images)  │    │ • Confidence    │            │
│  │                 │    │ • Text combine  │    │   scoring       │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐                                    │
│  │ Rules Evaluator │    │ Workflow        │                                    │
│  │     Agent       │◀───│ Orchestrator    │                                    │
│  │                 │    │                 │                                    │
│  │ • GDS/TDS calc  │    │ • Agent coord   │                                    │
│  │ • Stress test   │    │ • Data merging  │                                    │
│  │ • Decision logic│    │ • Error handling│                                    │
│  │ • Document reqs │    │ • Response prep │                                    │
│  └─────────────────┘    └─────────────────┘                                    │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           DATABASE LAYER                                        │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┐ │
│  │                           SUPABASE                                          │ │
│  │                                                                             │ │
│  │  ┌─────────────────────────────────────────────────────────────────────┐   │ │
│  │  │                    applications table                               │   │ │
│  │  │                                                                     │   │ │
│  │  │ • Personal Info (name, age, visa, marital)                         │   │ │
│  │  │ • Financial Info (income, credit, loan amount)                     │   │ │
│  │  │ • Employment Info (status, title, employer)                        │   │ │
│  │  │ • Underwriting Metrics (GDS, TDS, stress test)                     │   │ │
│  │  │ • AI Analysis (confidence scores, decisions)                       │   │ │
│  │  │ • Document Info (file names, processing status)                    │   │ │
│  │  │ • Timestamps (created, updated)                                    │   │ │
│  │  └─────────────────────────────────────────────────────────────────────┘   │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📋 Detailed Process Flow

### **Phase 1: User Interface & Navigation**

#### **1.1 Landing Page (index.html)**
- **Entry Point**: User visits the application
- **Choices**: 
  - "New Application" → Start fresh application
  - "Returning Application" → Continue existing application
- **Features**: Information panels with required documents and guidance

#### **1.2 New Application Flow**
```
Landing Page → New Application Interface → Document Upload → Processing → Results
```

#### **1.3 Returning Application Flow**
```
Landing Page → Returning Application Interface → Enter Application ID → Status Check → Upload Missing Docs → Processing → Updated Results
```

### **Phase 2: Document Processing Pipeline**

#### **2.1 Document Upload Agent**
- **Input**: Multiple files (PDF, DOCX, JPG, PNG)
- **Process**:
  - File type validation
  - Secure storage in `uploads/` directory
  - Unique filename generation
  - File cleanup after processing
- **Output**: List of processed file paths

#### **2.2 Text Extractor Agent**
- **Input**: File paths from Document Upload Agent
- **Process**:
  - **PDF**: PyMuPDF + pdfplumber for text extraction
  - **DOCX**: python-docx for document parsing
  - **Images**: OpenCV + pytesseract (OCR) for text recognition
  - **Combination**: Merge all extracted text into single string
- **Output**: Combined text content from all documents

#### **2.3 LLM Parser Agent**
- **Input**: Combined text from Text Extractor
- **Process**:
  - OpenAI GPT-4 API call with structured prompt
  - Field extraction with confidence scoring
  - JSON response parsing and validation
  - Fallback to mock data if API fails
- **Output**: Structured `ParsedFields` object with confidence scores

#### **2.4 Rules Evaluator Agent**
- **Input**: ParsedFields from LLM Parser
- **Process**:
  - **Critical Fields Check**: Verify required information
  - **Underwriting Metrics Calculation**:
    - GDS Ratio (Gross Debt Service)
    - TDS Ratio (Total Debt Service)
    - Stress Test (5.25% qualification rate)
    - Employment Stability Score (0-100)
    - Credit History Score (0-100)
  - **Decision Logic**: Apply Canadian mortgage rules
  - **Document Requirements**: Identify missing information
- **Output**: `UnderwritingDecision` with decision, score, and reason

### **Phase 3: Database Operations**

#### **3.1 Data Storage**
- **New Applications**: Create new record in Supabase
- **Returning Applications**: Update existing incomplete application
- **Data Merging**: Combine new information with existing data
- **JSON Storage**: Convert arrays and objects to JSON strings

#### **3.2 Data Retrieval**
- **Application Status**: Check current application state
- **Dashboard Statistics**: Real-time application counts
- **Application Analysis**: Detailed metrics and scores
- **Document Recommendations**: Missing document lists

### **Phase 4: Response Generation**

#### **4.1 User Response**
- **Application ID**: Unique identifier for tracking
- **Extracted Fields**: All parsed information
- **Decision**: approve/conditional_approve/rework/reject/missing_documents
- **Confidence Scores**: Per-field confidence indicators
- **Message**: User-friendly status message

#### **4.2 Dashboard Response**
- **Statistics**: Total, pending, completed, approved, rejected counts
- **Recent Applications**: Latest application summaries
- **Detailed Analysis**: Financial metrics, AI analysis, recommendations

---

## 🔧 Technical Architecture

### **Frontend Technologies**
- **HTML5**: Structure and layout
- **CSS3**: Styling with CSS variables and animations
- **JavaScript**: Dynamic interactions and API calls
- **Fetch API**: Backend communication

### **Backend Technologies**
- **FastAPI**: High-performance web framework
- **SQLAlchemy**: Database ORM
- **Uvicorn**: ASGI server
- **OpenAI GPT-4**: AI-powered text parsing
- **OCR Libraries**: pytesseract, OpenCV, Pillow
- **Document Parsing**: PyMuPDF, pdfplumber, python-docx

### **Database**
- **Supabase**: PostgreSQL cloud database
- **Connection Pooling**: Optimized database connections
- **JSON Storage**: Complex data structures
- **Real-time Updates**: Live dashboard statistics

### **File Processing**
- **Supported Formats**: PDF, DOCX, JPG, PNG
- **OCR Capabilities**: Image-to-text conversion
- **Security**: Temporary file storage with cleanup
- **Validation**: File type and size checks

---

## 📊 Decision Logic

### **Canadian Mortgage Underwriting Rules**

#### **Approval Criteria**
- Income ≥ $50,000
- Credit Score ≥ 680
- GDS Ratio ≤ 39%
- TDS Ratio ≤ 44%
- Passes Stress Test (5.25% rate)
- Employment verification
- Complete documentation

#### **Decision Types**
1. **approve**: Meets all criteria
2. **conditional_approve**: Meets most criteria, needs additional docs
3. **rework**: Borderline cases, needs clarification
4. **reject**: Does not meet minimum requirements
5. **missing_documents**: Critical information missing

#### **Special Considerations**
- **High Income**: $150K+ with good credit
- **Excellent Credit**: 800+ with reasonable income
- **Government Employees**: Stable employment benefits
- **Professionals**: Designation-based approvals
- **Self-Employed**: Additional documentation required
- **New Immigrants**: Visa status considerations

---

## 🔄 Error Handling & Resilience

### **API Failures**
- OpenAI API fallback to mock data
- Database connection retry logic
- Graceful error messages to users

### **File Processing**
- Invalid file type rejection
- OCR failure handling
- Document parsing error recovery

### **Data Validation**
- Missing field detection
- Confidence score validation
- Decision logic verification

---

## 📈 Performance Optimizations

### **Database**
- Connection pooling (5-15 connections)
- Connection recycling (5-minute intervals)
- Pre-ping verification
- Timeout handling (10 seconds)

### **File Processing**
- Parallel document processing
- Temporary file cleanup
- Memory-efficient text extraction

### **AI Processing**
- Structured prompts for efficiency
- Confidence scoring for quality
- Fallback mechanisms for reliability

---

## 🎯 Key Features

### **User Experience**
- Intuitive landing page with clear choices
- Real-time processing status
- Detailed information panels
- Application tracking with IDs
- Missing document guidance

### **Administrative**
- Real-time dashboard statistics
- Application analysis and metrics
- Document processing insights
- Decision tracking and history

### **Technical**
- Scalable agent-based architecture
- Robust error handling
- Comprehensive logging
- Security best practices
- Performance optimization

---

## 🚀 Deployment & Usage

### **Local Development**
```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
# Create .env file with Supabase and OpenAI credentials

# Start backend server
uvicorn app.main:app --reload

# Open frontend
# Navigate to index.html in browser
```

### **Production Considerations**
- Environment variable management
- Database connection optimization
- File storage security
- API rate limiting
- Monitoring and logging
- Backup and recovery

This workflow represents a complete, production-ready AI-powered loan underwriting system with comprehensive document processing, intelligent analysis, and user-friendly interfaces. 