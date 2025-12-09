import { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate, Link } from 'react-router-dom';
import './App.css'
import Navbar from './components/Navbar';
import DocumentAnalyzer from './components/DocumentAnalyzer'
import UserProfile from './components/UserProfile'
import FormWizard from './components/FormWizard'; // Import FormWizard

function App() {
  return (
    <Router>
        <div className="app-container">
            <Navbar />
            <main className="main-content" style={{padding: '2rem', maxWidth: '1200px', margin: '0 auto'}}>
                <Routes>
                    <Route path="/" element={<Home />} />
                    <Route path="/profile" element={<UserProfile />} />
                    <Route path="/analyze-document" element={<DocumentAnalyzer />} /> {/* Updated route */}
                    <Route path="/forms/:formId" element={<FormWizard />} /> {/* New FormWizard route */}
                    <Route path="*" element={<Navigate to="/" />} />
                </Routes>
            </main>
        </div>
    </Router>
  )
}

const Home = () => {
    const handleLogin = () => {
        window.location.href = 'http://localhost:8000/auth/login/';
    };

    return (
        <div style={{textAlign: 'center', marginTop: '4rem'}}>
            <h1 style={{fontSize: '3rem', marginBottom: '1rem', color: '#2c3e50'}}>AdultingOS V2</h1>
            <p style={{fontSize: '1.2rem', color: '#7f8c8d', marginBottom: '3rem'}}>
                Your AI-powered assistant for navigating Canadian government forms.
            </p>
            
            <div className="features-grid" style={{display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '2rem', marginBottom: '4rem'}}>
                <FeatureCard 
                    title="Smart Auto-fill" 
                    desc="Upload any form and let our AI fill it with your profile data automatically."
                />
                <FeatureCard 
                    title="Plain Language" 
                    desc="We translate complex legalese into simple, easy-to-understand summaries."
                />
                <FeatureCard 
                    title="Secure Profile" 
                    desc="Your data is encrypted and stored securely. You control what you share."
                />
            </div>

            <div className="card" style={{padding: '2rem', backgroundColor: '#f8f9fa', borderRadius: '12px', display: 'inline-block'}}>
                <h3 style={{marginTop: 0}}>Get Started</h3>
                <button 
                    onClick={handleLogin}
                    style={{
                        backgroundColor: '#3498db',
                        color: 'white',
                        border: 'none',
                        padding: '1rem 2rem',
                        fontSize: '1.1rem',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        marginTop: '1rem'
                    }}
                >
                    Login with Google
                </button>
            </div>

            <div style={{marginTop: '3rem'}}>
                <h3>Test Guided Workflow</h3>
                <Link to="/forms/TEST001" style={{textDecoration: 'none', color: '#3498db', fontSize: '1.1rem', fontWeight: 'bold'}}>
                    Go to Dummy Form (TEST001)
                </Link>
            </div>
        </div>
    );
}

const FeatureCard = ({ title, desc }) => (
    <div style={{padding: '1.5rem', border: '1px solid #eee', borderRadius: '8px', textAlign: 'left'}}>
        <h3 style={{color: '#2c3e50', marginTop: 0}}>{title}</h3>
        <p style={{color: '#7f8c8d', lineHeight: 1.6}}>{desc}</p>
    </div>
)

export default App