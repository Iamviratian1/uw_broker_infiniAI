import React from 'react';
import { useNavigate } from 'react-router-dom';

const LandingPage = () => {
  const navigate = useNavigate();

  return (
    <div className="container">
      <div className="header text-center">
        <h1>🤖 infiniAI Underwriter</h1>
        <p>AI-Powered Loan Underwriting System</p>
      </div>

      <div className="grid">
        <div className="card" onClick={() => navigate('/application?type=new')}>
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

        <div className="card" onClick={() => navigate('/application?type=returning')}>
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
};

export default LandingPage; 