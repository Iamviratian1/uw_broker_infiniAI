import React, { useState } from 'react';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [applicationId, setApplicationId] = useState('');
  const [status, setStatus] = useState(null);
  const [applicationDetails, setApplicationDetails] = useState(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [files, setFiles] = useState([]);
  const [notification, setNotification] = useState(null);

  // Notification system
  const showNotification = (message, type = 'info') => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 5000); // Auto-hide after 5 seconds
  };

  const checkStatus = async () => {
    if (!applicationId) return;
    
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/application-status/${applicationId}`);
      if (response.ok) {
        const data = await response.json();
        setStatus(data);
        
        // If application exists, get detailed information including metrics
        if (!data.error) {
          await getApplicationDetails();
        }
        
        showNotification('Application status retrieved successfully', 'success');
      } else if (response.status === 404) {
        setStatus({ error: 'Application not found' });
        showNotification('Application not found', 'error');
      } else {
        throw new Error('Failed to check status');
      }
    } catch (error) {
      console.error('Error checking status:', error);
      setStatus({ error: 'Error checking application status' });
      showNotification('Error checking application status', 'error');
    } finally {
      setLoading(false);
    }
  };

  const getApplicationDetails = async () => {
    try {
      const response = await fetch(`http://localhost:8000/application-details/${applicationId}`);
      if (response.ok) {
        const data = await response.json();
        setApplicationDetails(data);
      }
    } catch (error) {
      console.error('Error getting application details:', error);
    }
  };

  const handleFileUpload = (event) => {
    setFiles(Array.from(event.target.files));
  };

  const uploadFiles = async () => {
    if (files.length === 0) {
      showNotification('Please select at least one file', 'warning');
      return;
    }

    setLoading(true);
    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('files', file);
      });
      
      if (applicationId) {
        formData.append('application_id', applicationId);
      }

      const response = await fetch('http://localhost:8000/upload-documents', {
        method: 'POST',
        body: formData
      });

      const data = await response.json();
      
      if (response.ok) {
        showNotification('Files uploaded successfully!', 'success');
        setResults(data);
        if (data.application_id) {
          setApplicationId(data.application_id.toString());
        }
        setFiles([]);
        
        // Refresh status if we have an application ID
        if (applicationId) {
          await checkStatus();
        }
      } else {
        throw new Error(data.detail || 'Upload failed');
      }
    } catch (error) {
      showNotification(`Upload failed: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const renderHomePage = () => (
    <div className="container">
      <div className="header text-center">
        <h1>🤖 infiniAI Underwriter</h1>
        <p>AI-Powered Loan Underwriting System</p>
      </div>

      <div className="grid">
        <div className="card" onClick={() => {
          setCurrentPage('new');
          setResults(null);
          setFiles([]);
          setApplicationId('');
          setStatus(null);
        }}>
          <div className="text-center">
            <div style={{
              width: '80px',
              height: '80px',
              background: 'linear-gradient(135deg, #2563eb, #7c3aed)',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'white',
              fontSize: '2rem',
              margin: '0 auto 1.5rem',
              boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1)'
            }}>
              ➕
            </div>
            <h2>New Application</h2>
            <p>Start a fresh loan application by uploading your documents. 
               Our AI will analyze your information and provide an instant decision.</p>
            <button className="button">
              Start New Application
            </button>
          </div>
        </div>

        <div className="card" onClick={() => {
          setCurrentPage('returning');
          setResults(null);
          setFiles([]);
          setStatus(null);
        }}>
          <div className="text-center">
            <div style={{
              width: '80px',
              height: '80px',
              background: 'linear-gradient(135deg, #2563eb, #7c3aed)',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'white',
              fontSize: '2rem',
              margin: '0 auto 1.5rem',
              boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1)'
            }}>
              🔍
            </div>
            <h2>Returning Application</h2>
            <p>Continue with an existing application or check the status of your 
               previous submission using your Application ID.</p>
            <button className="button">
              Continue Application
            </button>
          </div>
        </div>
      </div>
    </div>
  );

  const renderNewApplicationPage = () => (
    <div className="container">
      <div className="header">
        <button className="back-button" onClick={() => setCurrentPage('home')}>
          ← Back to Home
        </button>
        <h1>New Application</h1>
      </div>

      <div className="grid">
        {/* Upload Section */}
        <div className="card">
          <div className="card-header">
            <span className="icon">📄</span>
            <h2>Upload Documents</h2>
          </div>
          <p>Upload your documents for processing. Supported formats: PDF, DOCX, JPG, PNG.</p>
          
          <div className="file-upload-area">
            <input
              type="file"
              multiple
              onChange={handleFileUpload}
              accept=".pdf,.docx,.jpg,.jpeg,.png"
              style={{ display: 'none' }}
              id="file-input"
            />
            <label htmlFor="file-input" className="file-input-label">
              Choose Files
            </label>
            {files.length > 0 && (
              <div className="file-list">
                <p>{files.length} file(s) selected:</p>
                <ul>
                  {files.map((file, index) => (
                    <li key={index}>{file.name}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
          
          <button 
            className="primary-button" 
            onClick={uploadFiles}
            disabled={loading || files.length === 0}
          >
            {loading ? 'Processing...' : 'Process Application'}
          </button>
        </div>

        {/* Results Section */}
        {results && (
          <div className="dashboard-container">
            {/* Application Summary Card */}
            <div className="dashboard-card summary-card">
              <div className="card-header">
                <span className="icon">📊</span>
                <h2>Application Summary</h2>
              </div>
              
              <div className="summary-grid">
                <div className="summary-item">
                  <div className="summary-label">Application ID</div>
                  <div className="summary-value">{results.application_id}</div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Decision</div>
                  <div className={`summary-value decision-badge ${results.decision?.decision}`}>
                    {results.decision?.decision?.toUpperCase()}
                  </div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Score</div>
                  <div className="summary-value score-value">{results.decision?.score}/100</div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Status</div>
                  <div className="summary-value status-badge">Processed</div>
                </div>
              </div>
            </div>

            {/* Profile Dashboard */}
            <div className="dashboard-card profile-card">
              <div className="card-header">
                <span className="icon">👤</span>
                <h2>User Profile Dashboard</h2>
              </div>
              
              <div className="profile-grid">
                {/* Personal Information */}
                <div className="profile-section">
                  <h3>👤 Personal Information</h3>
                  <div className="profile-data">
                    <div className="data-row">
                      <span className="data-label">Full Name:</span>
                      <span className="data-value">{results.parsed_fields.full_name || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.full_name !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.full_name ? 'high' : 'low'}`}>
                          {results.confidence_scores.full_name ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Age:</span>
                      <span className="data-value">{results.parsed_fields.age || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.age !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.age ? 'high' : 'low'}`}>
                          {results.confidence_scores.age ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Marital Status:</span>
                      <span className="data-value">{results.parsed_fields.marital_status || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.marital_status !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.marital_status ? 'high' : 'low'}`}>
                          {results.confidence_scores.marital_status ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Visa Status:</span>
                      <span className="data-value">{results.parsed_fields.visa_status || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.visa_status !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.visa_status ? 'high' : 'low'}`}>
                          {results.confidence_scores.visa_status ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Dependents:</span>
                      <span className="data-value">{results.parsed_fields.number_of_dependents || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.number_of_dependents !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.number_of_dependents ? 'high' : 'low'}`}>
                          {results.confidence_scores.number_of_dependents ? '✓' : '?'}
                        </span>
                      }
                    </div>
                  </div>
                </div>

                {/* Financial Information */}
                <div className="profile-section">
                  <h3>💰 Financial Information</h3>
                  <div className="profile-data">
                    <div className="data-row">
                      <span className="data-label">Annual Income:</span>
                      <span className="data-value">{results.parsed_fields.income ? `$${results.parsed_fields.income.toLocaleString()}` : 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.income !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.income ? 'high' : 'low'}`}>
                          {results.confidence_scores.income ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Credit Score:</span>
                      <span className="data-value">{results.parsed_fields.credit_score || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.credit_score !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.credit_score ? 'high' : 'low'}`}>
                          {results.confidence_scores.credit_score ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Loan Amount:</span>
                      <span className="data-value">{results.parsed_fields.loan_amount ? `$${results.parsed_fields.loan_amount.toLocaleString()}` : 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.loan_amount !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.loan_amount ? 'high' : 'low'}`}>
                          {results.confidence_scores.loan_amount ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Loan Type:</span>
                      <span className="data-value">{results.parsed_fields.loan_type || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.loan_type !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.loan_type ? 'high' : 'low'}`}>
                          {results.confidence_scores.loan_type ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Monthly Expenses:</span>
                      <span className="data-value">{results.parsed_fields.monthly_expenses ? `$${results.parsed_fields.monthly_expenses.toLocaleString()}` : 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.monthly_expenses !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.monthly_expenses ? 'high' : 'low'}`}>
                          {results.confidence_scores.monthly_expenses ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    {results.parsed_fields.existing_loans && results.parsed_fields.existing_loans.length > 0 && (
                      <div className="data-row">
                        <span className="data-label">Existing Loans:</span>
                        <div className="data-value">
                          <ul className="loan-list">
                            {results.parsed_fields.existing_loans.map((loan, index) => (
                              <li key={index}>{loan}</li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Employment Information */}
                <div className="profile-section">
                  <h3>💼 Employment Information</h3>
                  <div className="profile-data">
                    <div className="data-row">
                      <span className="data-label">Employment Status:</span>
                      <span className="data-value">{results.parsed_fields.employment_status || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.employment_status !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.employment_status ? 'high' : 'low'}`}>
                          {results.confidence_scores.employment_status ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Job Title:</span>
                      <span className="data-value">{results.parsed_fields.job_title || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.job_title !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.job_title ? 'high' : 'low'}`}>
                          {results.confidence_scores.job_title ? '✓' : '?'}
                        </span>
                      }
                    </div>
                    <div className="data-row">
                      <span className="data-label">Employer:</span>
                      <span className="data-value">{results.parsed_fields.employer_name || 'Not provided'}</span>
                      {results.confidence_scores && results.confidence_scores.employer_name !== undefined && 
                        <span className={`confidence-badge ${results.confidence_scores.employer_name ? 'high' : 'low'}`}>
                          {results.confidence_scores.employer_name ? '✓' : '?'}
                        </span>
                      }
                    </div>
                  </div>
                </div>

                {/* Underwriting Metrics */}
                <div className="profile-section">
                  <h3>📈 Underwriting Metrics</h3>
                  <div className="profile-data">
                    <div className="data-row">
                      <span className="data-label">GDS Ratio:</span>
                      <span className="data-value metric-value">
                        {results.parsed_fields.gds_ratio ? `${results.parsed_fields.gds_ratio.toFixed(1)}%` : 'Not calculated'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">TDS Ratio:</span>
                      <span className="data-value metric-value">
                        {results.parsed_fields.tds_ratio ? `${results.parsed_fields.tds_ratio.toFixed(1)}%` : 'Not calculated'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Stress Test:</span>
                      <span className={`data-value metric-value ${results.parsed_fields.stress_test_passed ? 'passed' : 'failed'}`}>
                        {results.parsed_fields.stress_test_passed !== null ? (results.parsed_fields.stress_test_passed ? 'Passed' : 'Failed') : 'Not tested'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Employment Stability:</span>
                      <span className="data-value metric-value">
                        {results.parsed_fields.employment_stability_score || 'Not calculated'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Credit History:</span>
                      <span className="data-value metric-value">
                        {results.parsed_fields.credit_history_score || 'Not calculated'}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Decision Details */}
            <div className="dashboard-card decision-card">
              <div className="card-header">
                <span className="icon">📋</span>
                <h2>Decision Details</h2>
              </div>
              
              <div className="reason-section">
                <p>{results.decision?.reason}</p>
                
                {/* Display missing document suggestions */}
                {results.decision?.decision === 'missing_documents' && results.decision?.missing_documents && (
                  <div className="missing-documents-section">
                    <h4>📋 Required Documents:</h4>
                    <div className="document-suggestions">
                      {results.decision.missing_documents.required_documents?.map((doc, index) => (
                        <div key={index} className="document-suggestion">
                          {doc}
                        </div>
                      ))}
                    </div>
                    <div className="upload-missing-button">
                      <button 
                        className="secondary-button"
                        onClick={() => {
                          setApplicationId(results.application_id.toString());
                          setCurrentPage('returning');
                        }}
                      >
                        📤 Continue with Missing Documents
                      </button>
                    </div>
                  </div>
                )}
              </div>
              
              <div className="application-id-note">
                <p>Save your Application ID: <strong>{results.application_id}</strong></p>
                <p>You can use this ID to check your application status later.</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );

  const renderReturningApplicationPage = () => (
    <div className="container">
      <div className="mb-4">
        <button className="button" onClick={() => setCurrentPage('home')} style={{ marginRight: '10px' }}>
          ← Back to Home
        </button>
        <h1>Returning Application</h1>
      </div>

      <div className="card">
        <h3>🔍 Check Application Status</h3>
        <div className="form-group">
          <label>Application ID:</label>
          <input
            type="text"
            value={applicationId}
            onChange={(e) => setApplicationId(e.target.value)}
            placeholder="Enter your Application ID"
          />
        </div>
        <button 
          className="button" 
          onClick={checkStatus}
          disabled={loading || !applicationId}
        >
          {loading ? 'Checking...' : 'Check Status'}
        </button>
        
        {status && (
          <div className={`alert ${status.error ? 'alert-error' : 'alert-info'}`}>
            {status.error ? (
              status.error
            ) : (
              <>
                <strong>Application Found</strong><br />
                Status: {status.status || 'Unknown'}<br />
                Decision: {status.decision || 'Unknown'}<br />
                {status.reason && (
                  <>
                    Reason: {status.reason}<br />
                    {(status.status === 'missing_documents' || 
                      status.status === 'incomplete' || 
                      status.decision === 'missing_documents') && (
                      <div style={{ marginTop: '15px' }}>
                        <button 
                          className="button" 
                          onClick={() => setCurrentPage('upload_missing')}
                          style={{ 
                            marginTop: '10px',
                            background: 'linear-gradient(135deg, #e74c3c, #c0392b)',
                            color: 'white'
                          }}
                        >
                          📤 Upload Missing Documents
                        </button>
                        <p style={{ marginTop: '10px', fontSize: '14px', color: '#666' }}>
                          Click the button above to upload the required documents and continue your application.
                        </p>
                      </div>
                    )}
                  </>
                )}
              </>
            )}
          </div>
        )}

        {/* Display detailed application information if available */}
        {applicationDetails && (
          <div className="dashboard-container">
            {/* Application Summary Card */}
            <div className="dashboard-card summary-card">
              <div className="card-header">
                <span className="icon">📊</span>
                <h2>Application Summary</h2>
              </div>
              <div className="summary-grid">
                <div className="summary-item">
                  <div className="summary-label">Application ID</div>
                  <div className="summary-value">{applicationDetails.application_id}</div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Decision</div>
                  <div className="summary-value">
                    <span className={`decision-badge ${applicationDetails.decision}`}>
                      {applicationDetails.decision}
                    </span>
                  </div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Score</div>
                  <div className="summary-value score-value">{applicationDetails.score}/100</div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Status</div>
                  <div className="summary-value">
                    <span className="status-badge">{applicationDetails.status}</span>
                  </div>
                </div>
              </div>
            </div>

            {/* User Profile Dashboard */}
            <div className="dashboard-card profile-card">
              <div className="card-header">
                <span className="icon">👤</span>
                <h2>User Profile Dashboard</h2>
              </div>
              <div className="profile-grid">
                {/* Personal Information */}
                <div className="profile-section">
                  <h3>👤 Personal Information</h3>
                  <div className="profile-data">
                    <div className="data-row">
                      <span className="data-label">Full Name:</span>
                      <span className="data-value">{applicationDetails.application_data?.full_name || 'Not provided'}</span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Age:</span>
                      <span className="data-value">{applicationDetails.application_data?.age || 'Not provided'}</span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Marital Status:</span>
                      <span className="data-value">{applicationDetails.application_data?.marital_status || 'Not provided'}</span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Visa Status:</span>
                      <span className="data-value">{applicationDetails.application_data?.visa_status || 'Not provided'}</span>
                    </div>
                  </div>
                </div>

                {/* Financial Information */}
                <div className="profile-section">
                  <h3>💰 Financial Information</h3>
                  <div className="profile-data">
                    <div className="data-row">
                      <span className="data-label">Annual Income:</span>
                      <span className="data-value">
                        {applicationDetails.application_data?.income ? `$${applicationDetails.application_data.income.toLocaleString()}` : 'Not provided'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Credit Score:</span>
                      <span className="data-value">{applicationDetails.application_data?.credit_score || 'Not provided'}</span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Loan Amount:</span>
                      <span className="data-value">
                        {applicationDetails.application_data?.loan_amount ? `$${applicationDetails.application_data.loan_amount.toLocaleString()}` : 'Not provided'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Monthly Expenses:</span>
                      <span className="data-value">
                        {applicationDetails.application_data?.monthly_expenses ? `$${applicationDetails.application_data.monthly_expenses.toLocaleString()}` : 'Not provided'}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Employment Information */}
                <div className="profile-section">
                  <h3>💼 Employment Information</h3>
                  <div className="profile-data">
                    <div className="data-row">
                      <span className="data-label">Employment Status:</span>
                      <span className="data-value">{applicationDetails.application_data?.employment_status || 'Not provided'}</span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Job Title:</span>
                      <span className="data-value">{applicationDetails.application_data?.job_title || 'Not provided'}</span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Employer:</span>
                      <span className="data-value">{applicationDetails.application_data?.employer_name || 'Not provided'}</span>
                    </div>
                  </div>
                </div>

                {/* Underwriting Metrics */}
                <div className="profile-section">
                  <h3>📈 Underwriting Metrics</h3>
                  <div className="profile-data">
                    <div className="data-row">
                      <span className="data-label">GDS Ratio:</span>
                      <span className="data-value metric-value">
                        {applicationDetails.application_data?.gds_ratio ? `${applicationDetails.application_data.gds_ratio.toFixed(1)}%` : 'Not calculated'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">TDS Ratio:</span>
                      <span className="data-value metric-value">
                        {applicationDetails.application_data?.tds_ratio ? `${applicationDetails.application_data.tds_ratio.toFixed(1)}%` : 'Not calculated'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Stress Test:</span>
                      <span className={`data-value metric-value ${applicationDetails.application_data?.stress_test_passed ? 'passed' : 'failed'}`}>
                        {applicationDetails.application_data?.stress_test_passed !== null ? (applicationDetails.application_data.stress_test_passed ? 'Passed' : 'Failed') : 'Not tested'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Employment Stability:</span>
                      <span className="data-value metric-value">
                        {applicationDetails.application_data?.employment_stability_score || 'Not calculated'}
                      </span>
                    </div>
                    <div className="data-row">
                      <span className="data-label">Credit History:</span>
                      <span className="data-value metric-value">
                        {applicationDetails.application_data?.credit_history_score || 'Not calculated'}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Decision Details */}
            <div className="dashboard-card decision-card">
              <div className="card-header">
                <span className="icon">📋</span>
                <h2>Decision Details</h2>
              </div>
              <div className="reason-section">
                <p>{applicationDetails.reason}</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );

  const renderUploadMissingPage = () => (
    <div className="container">
      <div className="mb-4">
        <button className="button" onClick={() => setCurrentPage('returning')} style={{ marginRight: '10px' }}>
          ← Back to Status Check
        </button>
        <h1>Upload Missing Documents</h1>
      </div>

      <div className="card">
        <h3>📤 Upload Missing Documents</h3>
        <p>Please upload the missing documents for Application ID: {applicationId}</p>
        <input 
          type="file" 
          multiple 
          accept=".pdf,.docx,.jpg,.jpeg,.png" 
          onChange={handleFileUpload}
        />
        {files.length > 0 && (
          <div className="mt-4">
            <p><strong>Selected files ({files.length}):</strong></p>
            <ul>
              {files.map((file, index) => (
                <li key={index}>{file.name}</li>
              ))}
            </ul>
          </div>
        )}
        <button 
          className="button" 
          style={{ marginTop: '10px' }}
          onClick={uploadFiles}
          disabled={loading || files.length === 0}
        >
          {loading ? 'Processing...' : 'Upload and Process'}
        </button>
      </div>

      {results && (
        <div className="card mt-4">
          <h3>📊 Updated Application Results</h3>
          <div className="grid">
            <div>
              <strong>Application ID:</strong> {results.application_id || 'N/A'}
            </div>
            <div>
              <strong>Decision:</strong> {results.decision?.decision || 'N/A'}
            </div>
            <div>
              <strong>Score:</strong> {results.decision?.score || 'N/A'}
            </div>
            <div>
              <strong>Reason:</strong> {results.decision?.reason || 'N/A'}
            </div>
          </div>
        </div>
      )}
    </div>
  );

  return (
    <div className="App">
      {currentPage === 'home' && renderHomePage()}
      {currentPage === 'new' && renderNewApplicationPage()}
      {currentPage === 'returning' && renderReturningApplicationPage()}
      {currentPage === 'upload_missing' && renderUploadMissingPage()}
      <Notification notification={notification} />
    </div>
  );
}

export default App;

// Notification component
const Notification = ({ notification }) => {
  if (!notification) return null;

  const getNotificationStyle = (type) => {
    const baseStyle = {
      position: 'fixed',
      top: '20px',
      right: '20px',
      padding: '15px 20px',
      borderRadius: '8px',
      color: 'white',
      fontWeight: '500',
      zIndex: 1000,
      maxWidth: '400px',
      boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
      animation: 'slideIn 0.3s ease-out'
    };

    switch (type) {
      case 'success':
        return { ...baseStyle, backgroundColor: '#10b981' };
      case 'error':
        return { ...baseStyle, backgroundColor: '#ef4444' };
      case 'warning':
        return { ...baseStyle, backgroundColor: '#f59e0b' };
      default:
        return { ...baseStyle, backgroundColor: '#3b82f6' };
    }
  };

  return (
    <div style={getNotificationStyle(notification.type)}>
      {notification.message}
    </div>
  );
};
