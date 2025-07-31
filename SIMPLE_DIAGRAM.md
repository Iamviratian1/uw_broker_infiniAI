# AI-Powered Loan Underwriting System - Simple Diagram

## 🎯 Simple Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           USER JOURNEY                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐                                                       │
│  │   User Visits   │                                                       │
│  │   Website       │                                                       │
│  └─────────┬───────┘                                                       │
│            │                                                               │
│            ▼                                                               │
│  ┌─────────────────┐                                                       │
│  │ Choose Option:  │                                                       │
│  │ • New App       │                                                       │
│  │ • Continue App  │                                                       │
│  └─────────┬───────┘                                                       │
│            │                                                               │
│            ▼                                                               │
│  ┌─────────────────┐                                                       │
│  │ Upload Documents│                                                       │
│  │ (PDF, DOCX,     │                                                       │
│  │  JPG, PNG)      │                                                       │
│  └─────────┬───────┘                                                       │
│            │                                                               │
│            ▼                                                               │
│  ┌─────────────────┐                                                       │
│  │ AI Processing   │                                                       │
│  │ • Extract Text  │                                                       │
│  │ • Parse Data    │                                                       │
│  │ • Analyze Rules │                                                       │
│  └─────────┬───────┘                                                       │
│            │                                                               │
│            ▼                                                               │
│  ┌─────────────────┐                                                       │
│  │ Get Results     │                                                       │
│  │ • Decision      │                                                       │
│  │ • Application ID│                                                       │
│  │ • Next Steps    │                                                       │
│  └─────────────────┘                                                       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🔄 Detailed Process Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           SYSTEM ARCHITECTURE                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐        │
│  │   Frontend      │    │    Backend      │    │   Database      │        │
│  │   (HTML/JS)     │◄──►│   (FastAPI)     │◄──►│   (Supabase)    │        │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘        │
│           │                       │                       │                │
│           │                       │                       │                │
│           ▼                       ▼                       ▼                │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐        │
│  │ • Upload Files  │    │ • Process Docs  │    │ • Store Data    │        │
│  │ • Show Results  │    │ • AI Analysis   │    │ • Track Apps    │        │
│  │ • Dashboard     │    │ • Rules Engine  │    │ • Generate IDs  │        │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🤖 AI Processing Steps

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           AI PROCESSING PIPELINE                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │   Document  │───▶│   Extract   │───▶│   AI Parse  │───▶│   Evaluate  │  │
│  │   Upload    │    │   Text      │    │   Fields    │    │   Rules     │  │
│  └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘  │
│         │                   │                   │                   │      │
│         ▼                   ▼                   ▼                   ▼      │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │ • Validate  │    │ • PDF Text  │    │ • OpenAI    │    │ • GDS/TDS   │  │
│  │ • Store     │    │ • DOCX Text │    │ • Extract   │    │ • Stress    │  │
│  │ • Cleanup   │    │ • OCR Image │    │ • Confidence│    │ • Decision  │  │
│  └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 📊 Decision Logic

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DECISION TREE                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐                                                       │
│  │   Application   │                                                       │
│  │   Received      │                                                       │
│  └─────────┬───────┘                                                       │
│            │                                                               │
│            ▼                                                               │
│  ┌─────────────────┐                                                       │
│  │ Missing Critical│                                                       │
│  │ Information?    │                                                       │
│  └─────────┬───────┘                                                       │
│            │                                                               │
│            ▼                                                               │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐        │
│  │      YES        │    │       NO        │    │                 │        │
│  │                 │    │                 │    │                 │        │
│  ▼                 │    ▼                 │    │                 │        │
│  ┌─────────────────┐    ┌─────────────────┐    │                 │        │
│  │ Request Missing │    │ Check Rules:    │    │                 │        │
│  │ Documents       │    │ • Income ≥50K   │    │                 │        │
│  │                 │    │ • Credit ≥680   │    │                 │        │
│  └─────────────────┘    │ • GDS ≤39%      │    │                 │        │
│                         │ • TDS ≤44%      │    │                 │        │
│                         └─────────┬───────┘    │                 │        │
│                                   │            │                 │        │
│                                   ▼            │                 │        │
│                         ┌─────────────────┐    │                 │        │
│                         │ All Rules Pass? │    │                 │        │
│                         └─────────┬───────┘    │                 │        │
│                                   │            │                 │        │
│                                   ▼            │                 │        │
│  ┌─────────────────┐    ┌─────────────────┐    │                 │        │
│  │                 │    │      YES        │    │                 │        │
│  │                 │    │                 │    │                 │        │
│  │                 │    ▼                 │    │                 │        │
│  │                 │    ┌─────────────────┐    │                 │        │
│  │                 │    │    APPROVE      │    │                 │        │
│  │                 │    └─────────────────┘    │                 │        │
│  │                 │                           │                 │        │
│  │                 │    ┌─────────────────┐    │                 │        │
│  │                 │    │      NO         │    │                 │        │
│  │                 │    │                 │    │                 │        │
│  │                 │    ▼                 │    │                 │        │
│  │                 │    ┌─────────────────┐    │                 │        │
│  │                 │    │  CONDITIONAL/   │    │                 │        │
│  │                 │    │  REWORK/REJECT  │    │                 │        │
│  │                 │    └─────────────────┘    │                 │        │
│  │                 │                           │                 │        │
│  └─────────────────┴───────────────────────────┴─────────────────┴─────────┘
```

## 📋 What the System Does

### **1. User Interface**
- **Landing Page**: Choose between new or returning application
- **Document Upload**: Drag & drop or select files
- **Results Display**: Show decision, application ID, and next steps
- **Dashboard**: View statistics and application history

### **2. Document Processing**
- **Supported Files**: PDF, DOCX, JPG, PNG
- **Text Extraction**: Convert documents to readable text
- **OCR Processing**: Extract text from images
- **Data Parsing**: AI extracts structured information

### **3. AI Analysis**
- **Field Extraction**: Name, income, credit score, employment, etc.
- **Confidence Scoring**: How sure the AI is about each field
- **Rule Evaluation**: Apply Canadian mortgage underwriting rules
- **Decision Making**: Approve, conditional, rework, or reject

### **4. Database Storage**
- **Supabase**: Cloud database for all applications
- **Application Tracking**: Unique IDs for each application
- **Data Persistence**: Store all extracted information
- **Real-time Updates**: Live dashboard statistics

## 🎯 Key Benefits

### **For Users**
- ✅ **Simple Process**: Just upload documents and get results
- ✅ **Clear Guidance**: Know exactly what documents are needed
- ✅ **Track Progress**: Application ID to check status
- ✅ **Fast Results**: AI processing in seconds

### **For Administrators**
- ✅ **Real-time Dashboard**: See all applications at a glance
- ✅ **Detailed Analytics**: Financial metrics and AI confidence
- ✅ **Decision Tracking**: Monitor approval/rejection rates
- ✅ **Document Management**: Track what's been uploaded

### **For the System**
- ✅ **Scalable**: Handle multiple applications simultaneously
- ✅ **Reliable**: Fallback mechanisms for AI failures
- ✅ **Secure**: Temporary file storage with cleanup
- ✅ **Accurate**: Canadian mortgage rules compliance

## 🚀 How to Use

### **For New Applications**
1. Visit the website
2. Click "New Application"
3. Upload required documents
4. Wait for AI processing
5. Get decision and application ID

### **For Returning Users**
1. Visit the website
2. Click "Returning Application"
3. Enter your application ID
4. Upload missing documents
5. Get updated decision

### **For Administrators**
1. Access dashboard
2. View real-time statistics
3. Analyze application details
4. Monitor system performance

This simple diagram shows how your AI-powered loan underwriting system makes the complex process of mortgage application review simple, fast, and accurate! 🎉 