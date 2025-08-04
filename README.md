# UW Broker - AI-Powered Loan Underwriting System

An intelligent loan underwriting system that uses AI to analyze documents and provide instant loan decisions based on Canadian mortgage standards.

## Features

### 🆕 New Features for Returning Users

- **Application Status Tracking**: Users can check their application status using their Application ID
- **Missing Document Detection**: The system identifies missing documents and provides specific recommendations
- **Document Upload for Existing Applications**: Users can upload additional documents to complete their applications
- **Real-time Status Updates**: Application status updates automatically when new documents are uploaded
- **Detailed Application Dashboard**: View all extracted information and underwriting metrics in a compact, professional interface

### Core Features

- **AI-Powered Document Analysis**: Extracts information from PDF, DOCX, JPG, and PNG files
- **Canadian Mortgage Underwriting Rules**: Comprehensive evaluation based on Canadian lending standards
- **Instant Decision Making**: Provides immediate approve/reject/conditional decisions
- **Underwriting Metrics Calculation**: Real-time calculation of GDS ratio, TDS ratio, stress test, employment stability, and credit history scores
- **Confidence Scoring**: Shows confidence levels for extracted information
- **Missing Document Recommendations**: Suggests specific documents needed to complete applications
- **Professional Dashboard**: Clean, compact interface that displays all information without scrolling

## Getting Started

### Prerequisites

- Python 3.8+
- Node.js 14+
- PostgreSQL database
- OpenAI API key

### Installation

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd uw_broker
   ```

2. **Backend Setup**
   ```bash
   pip install -r requirements.txt
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```

4. **Environment Configuration**
   Create a `.env` file in the root directory:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   DATABASE_URL=postgresql://username:password@localhost/uw_broker
   ```

5. **Database Setup**
   ```bash
   # Create database and run migrations
   python -c "from app.database import engine; from app.models import Base; Base.metadata.create_all(bind=engine)"
   ```

### Running the Application

1. **Start the Backend**
   ```bash
   cd uw_broker
   uvicorn app.main:app --reload --port 8000
   ```

2. **Start the Frontend**
   ```bash
   cd frontend
   npm start
   ```

3. **Access the Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Usage

### For New Users

1. Click "New Application" on the home page
2. Upload your documents (PDF, DOCX, JPG, PNG)
3. Receive instant analysis and decision with calculated underwriting metrics
4. Save your Application ID for future reference

### For Returning Users

1. Click "Returning Application" on the home page
2. Enter your Application ID
3. View your current application status and detailed dashboard
4. Upload missing documents if required
5. Track your application progress with real-time updates

### Application Status Types

- **Pending**: Application is being processed
- **Completed**: Application has been fully processed
- **Incomplete**: Missing required documents
- **Missing Documents**: Specific documents are needed

### Decision Types

- **Approve**: Application meets all criteria
- **Conditional Approve**: Approval with additional conditions
- **Rework**: Application needs review or clarification
- **Reject**: Application does not meet requirements
- **Missing Documents**: Cannot make decision without additional documents

## API Endpoints

### Core Endpoints

- `POST /upload-documents` - Upload and process documents for new or existing applications
- `GET /application-status/{id}` - Get application status
- `GET /application-details/{id}` - Get detailed application information with calculated metrics
- `GET /applications` - List all applications
- `GET /dashboard/stats` - Get dashboard statistics
- `GET /health` - Health check endpoint

### Enhanced Features

- **Calculated Metrics**: GDS ratio, TDS ratio, stress test results, employment stability score, credit history score
- **Missing Document Recommendations**: Specific document suggestions based on application data
- **Real-time Processing**: Instant document analysis and decision making

## Technical Architecture

### Backend (Python/FastAPI)

- **LangChain Orchestrator**: Coordinates multiple AI agents for end-to-end processing
- **Document Upload Agent**: Handles file validation, storage, and cleanup
- **Text Extractor Agent**: Extracts text from various document formats (PDF, DOCX, images)
- **LLM Parser Agent**: Uses OpenAI to parse structured information with confidence scoring
- **Rules Evaluator Agent**: Applies comprehensive Canadian mortgage underwriting rules and calculates metrics

### Frontend (React)

- **Modern UI**: Clean, responsive interface with professional dashboard design
- **Real-time Updates**: Live status updates and metric calculations
- **File Upload**: Drag-and-drop file upload with progress tracking
- **Status Tracking**: Visual application status indicators and decision badges
- **Compact Dashboard**: All information displayed in a single screen without scrolling

### Database (PostgreSQL)

- **SQLAlchemy ORM**: Database abstraction layer with comprehensive models
- **Application Model**: Stores all application data including calculated underwriting metrics
- **Status Tracking**: Real-time status updates and audit trail
- **Confidence Scores**: Stores confidence levels for extracted information

## Underwriting Metrics

The system calculates and displays comprehensive underwriting metrics:

### Calculated Metrics
- **GDS Ratio (Gross Debt Service)**: Maximum 39% for approval
- **TDS Ratio (Total Debt Service)**: Maximum 44% for approval
- **Stress Test**: Qualify at 5.25% or contract rate + 2%
- **Employment Stability Score**: 0-100 based on employment history and income
- **Credit History Score**: 0-100 based on credit score and debt history

### Decision Criteria
- **Credit Score**: Minimum 680 for approval
- **Income Requirements**: Minimum $50,000 annual income
- **Debt Ratios**: GDS ≤ 39%, TDS ≤ 44%
- **Stress Test**: Must pass at higher qualifying rate

## Missing Document Detection

The system automatically detects missing information and provides specific document recommendations:

### Critical Documents (Required)
- Government-issued ID (Passport, Driver's License)
- T4 Slip and Notice of Assessment (last 2 years)
- Credit Report from Equifax or TransUnion
- Employment Letter with salary confirmation
- Bank Statements (last 3 months)
- Property Appraisal (if applicable)

### Secondary Documents (Optional)
- Professional licenses and certifications
- Investment account statements
- Gift letters (if applicable)
- Additional financial documentation

## Project Structure

```
uw_broker/
├── app/                    # FastAPI backend
│   ├── agents/            # AI agents for document processing
│   │   ├── document_upload_agent.py
│   │   ├── text_extractor_agent.py
│   │   ├── llm_parser_agent.py
│   │   ├── rules_evaluator_agent.py
│   │   └── langchain_orchestrator.py
│   ├── main.py            # API endpoints and routing
│   ├── models.py          # Database models
│   ├── schemas.py         # Pydantic schemas
│   ├── database.py        # Database configuration
│   ├── config.py          # Application configuration
│   └── utils.py           # Utility functions
├── frontend/              # React frontend
│   ├── src/
│   │   ├── App.js         # Main application component
│   │   ├── App.css        # Styling and dashboard design
│   │   ├── components/    # React components
│   │   │   ├── LandingPage.jsx
│   │   │   └── ApplicationInterface.jsx
│   │   └── index.js       # Application entry point
│   └── package.json       # Frontend dependencies
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
└── .env                  # Environment variables (create this)
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, please contact the development team or create an issue in the repository.

## Acknowledgments

- Built with FastAPI and React
- Powered by OpenAI's GPT models
- Uses LangChain for AI orchestration
- Follows Canadian mortgage underwriting standards 