import { useState } from 'react'
import './App.css'
import DocumentAnalyzer from './components/DocumentAnalyzer'

function App() {
  const handleLogin = () => {
    // Redirect to Django backend login endpoint
    window.location.href = 'http://localhost:8000/auth/login/';
  };

  return (
    <>
      <h1>AdultingOS V2</h1>
      <div className="card">
        <button onClick={handleLogin}>
          Login with Google
        </button>
        <p>
          Secure authentication powered by OAuth 2.0
        </p>
      </div>
      
      <DocumentAnalyzer />
    </>
  )
}

export default App