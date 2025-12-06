import { useState } from 'react'
import './App.css'
import DocumentAnalyzer from './components/DocumentAnalyzer'
import UserProfile from './components/UserProfile'

function App() {
  const handleLogin = () => {
    // Redirect to Django backend login endpoint
    window.location.href = 'http://localhost:8000/auth/login/';
  };

  return (
    <>
      <h1>AdultingOS V2</h1>
      
      {/* Simple Auth UI for demo */}
      <div className="card">
        <button onClick={handleLogin}>
          Login with Google
        </button>
        <p style={{fontSize: '0.8rem', marginTop: '0.5rem'}}>
          Secure authentication powered by OAuth 2.0
        </p>
      </div>
      
      <UserProfile />
      
      <div style={{height: '3rem'}}></div>
      
      <DocumentAnalyzer />
    </>
  )
}

export default App