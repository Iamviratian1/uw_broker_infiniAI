import React, { useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';

const ApplicationInterface = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const applicationType = searchParams.get('type');
  
  const [applicationId, setApplicationId] = useState('');
  const [status, setStatus] = useState(null);
  const [applicationDetails, setApplicationDetails] = useState(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [files, setFiles] = useState([]);
  const [uploadLoading, setUploadLoading] = useState(false);

  const getStatusDisplay = (status) => {
    switch (status) {
      case 'pending': return '⏳ Pending Review';
      case 'completed': return '✅ Completed';
      case 'incomplete': return '📋 Incomplete - Documents Required';
      case 'missing_documents': return '📋 Missing Documents';
      default: return status || 'Unknown';
    }
  };

  const getDecisionDisplay = (decision) => {
    switch (decision) {
      case 'approve': return '✅ Approved';
      case 'conditional_approve': return '⚠️ Conditionally Approved';
      case 'rework': return '🔄 Needs Review';
      case 'reject': return '❌ Rejected';
      case 'missing_documents': return '📋 Missing Documents';
      default: return decision || 'Unknown';
    }
  };

  const checkStatus = async () => {
    if (!applicationId) return;
    
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/application-status/${applicationId}`);
      if (response.ok) {
        const data = await response.json();
        setStatus(data);
        
        // If application exists, get detailed information
        if (!data.error) {
          await getApplicationDetails();
        }
      } else if (response.status === 404) {
        setStatus({ error: 'Application not found' });
        setApplicationDetails(null);
      } else {
        throw new Error('Failed to check status');
      }
    } catch (error) {
      console.error('Error checking status:', error);
      setStatus({ error: 'Error checking application status' });
      setApplicationDetails(null);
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

  const handleFileChange = (e) => {
    setFiles(Array.from(e.target.files));
  };

  const uploadDocuments = async () => {
    if (files.length === 0) return;
    
    setUploadLoading(true);
    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('files', file);
      });
      
      // Add application ID if it exists (for returning users)
      if (applicationId) {
        formData.append('application_id', applicationId);
      }
      
      const response = await fetch('http://localhost:8000/upload-documents', {
        method: 'POST',
        body: formData,
      });
      
      if (response.ok) {
        const data = await response.json();
        console.log('Upload response:', data);
        setResults(data);
        if (data.application_id) {
          setApplicationId(data.application_id.toString());
        }
        // Refresh status after upload
        await checkStatus();
      } else {
        throw new Error('Upload failed');
      }
    } catch (error) {
      console.error('Error uploading documents:', error);
      alert('Error uploading documents. Please try again.');
    } finally {
      setUploadLoading(false);
    }
  };

  const handleUploadComplete = (data) => {
    setResults(data);
    if (data.application_id) {
      setApplicationId(data.application_id.toString());
    }
  };

  return (
    <div className="container">
      <div className="mb-4">
        <button className="button" onClick={() => navigate('/')} style={{ marginRight: '10px' }}>
          ← Back to Home
        </button>
        <h1>{applicationType === 'new' ? 'New Application' : 'Returning Application'}</h1>
      </div>

      <div className="grid">
        <div className="card">
          <h3>🔍 Application Status</h3>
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
                  <strong>Status:</strong> {getStatusDisplay(status.status)}<br />
                  <strong>Decision:</strong> {getDecisionDisplay(status.decision)}<br />
                  {status.score && <><strong>Score:</strong> {status.score}/100<br /></>}
                  {status.created_at && <><strong>Created:</strong> {new Date(status.created_at).toLocaleDateString()}<br /></>}
                </>
              )}
            </div>
          )}
        </div>

        {/* Application Details Section */}
        {applicationDetails && !applicationDetails.error && (
          <div className="card">
            <h3>📊 Application Details</h3>
            
            {/* Current Status */}
            <div className="status-section">
              <h4>Current Status</h4>
              <div className="status-grid">
                <div><strong>Status:</strong> {getStatusDisplay(applicationDetails.status)}</div>
                <div><strong>Decision:</strong> {getDecisionDisplay(applicationDetails.decision)}</div>
                <div><strong>Score:</strong> {applicationDetails.score || 'N/A'}/100</div>
                <div><strong>Can Upload More:</strong> {applicationDetails.can_upload_more ? 'Yes' : 'No'}</div>
              </div>
            </div>

            {/* Missing Documents Section */}
            {applicationDetails.missing_documents && 
             applicationDetails.missing_documents.required_documents && 
             applicationDetails.missing_documents.required_documents.length > 0 && (
              <div className="missing-documents-section">
                <h4>📋 Required Documents</h4>
                <p><strong>Missing Information:</strong> {applicationDetails.missing_documents.missing_fields?.join(', ') || 'Various fields'}</p>
                
                <div className="document-list">
                  <h5>Please upload the following documents:</h5>
                  <ul>
                    {applicationDetails.missing_documents.required_documents.map((doc, index) => (
                      <li key={index}>{doc}</li>
                    ))}
                  </ul>
                </div>

                {applicationDetails.missing_documents.optional_documents && 
                 applicationDetails.missing_documents.optional_documents.length > 0 && (
                  <div className="optional-documents">
                    <h5>Optional Documents (recommended):</h5>
                    <ul>
                      {applicationDetails.missing_documents.optional_documents.map((doc, index) => (
                        <li key={index}>{doc}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {applicationDetails.can_upload_more && (
                  <div className="upload-section">
                    <h5>📤 Upload Missing Documents</h5>
                    <input 
                      type="file" 
                      multiple 
                      accept=".pdf,.docx,.jpg,.jpeg,.png" 
                      onChange={handleFileChange}
                    />
                    <div style={{ marginTop: '10px', fontSize: '0.9em', color: '#666' }}>
                      {files.length > 0 && `Selected ${files.length} file(s): ${files.map(f => f.name).join(', ')}`}
                    </div>
                    <button 
                      className="button" 
                      style={{ marginTop: '10px', background: 'linear-gradient(135deg, #e74c3c, #c0392b)', color: 'white' }}
                      onClick={uploadDocuments}
                      disabled={uploadLoading || files.length === 0}
                    >
                      {uploadLoading ? 'Processing...' : 'Upload and Update Application'}
                    </button>
                  </div>
                )}
              </div>
            )}

            {/* Application Data Summary */}
            {applicationDetails.application_data && (
              <div className="application-data-section">
                <h4>📋 Application Information</h4>
                <div className="data-grid">
                  <div><strong>Name:</strong> {applicationDetails.application_data.full_name || 'Not provided'}</div>
                  <div><strong>Income:</strong> {applicationDetails.application_data.income ? `$${applicationDetails.application_data.income.toLocaleString()}` : 'Not provided'}</div>
                  <div><strong>Credit Score:</strong> {applicationDetails.application_data.credit_score || 'Not provided'}</div>
                  <div><strong>Loan Amount:</strong> {applicationDetails.application_data.loan_amount ? `$${applicationDetails.application_data.loan_amount.toLocaleString()}` : 'Not provided'}</div>
                  <div><strong>Employment:</strong> {applicationDetails.application_data.employment_status || 'Not provided'}</div>
                  <div><strong>Job Title:</strong> {applicationDetails.application_data.job_title || 'Not provided'}</div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* New Document Upload Section */}
        <div className="card">
          <h3>📤 Upload Documents</h3>
          <p>Upload your documents for processing. Supported formats: PDF, DOCX, JPG, PNG</p>
          <input 
            type="file" 
            multiple 
            accept=".pdf,.docx,.jpg,.jpeg,.png" 
            onChange={handleFileChange}
          />
          <div style={{ marginTop: '10px', fontSize: '0.9em', color: '#666' }}>
            {files.length > 0 && `Selected ${files.length} file(s): ${files.map(f => f.name).join(', ')}`}
          </div>
          <button 
            className="button" 
            style={{ marginTop: '10px' }}
            onClick={uploadDocuments}
            disabled={uploadLoading || files.length === 0}
          >
            {uploadLoading ? 'Processing...' : 'Process Application'}
          </button>
        </div>
      </div>

      {results && (
        <div className="card mt-4">
          <h3>📊 Application Results</h3>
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
};

export default ApplicationInterface; 