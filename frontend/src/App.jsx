import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate, Link } from 'react-router-dom';
import './App.css'
import Navbar from './components/Navbar';
import DocumentAnalyzer from './components/DocumentAnalyzer'
import UserProfile from './components/UserProfile'
import FormWizard from './components/FormWizard'; // Import FormWizard
import QuizTaker from './components/QuizTaker'; // Import QuizTaker
import FormSearch from './components/FormSearch'; // Import FormSearch

function App() {
  return (
    <Router>
        <div className="app-container">
            <Navbar />
            <main className="main-content" style={{padding: '2rem', maxWidth: '1200px', margin: '0 auto'}}>
                <Routes>
                    <Route path="/" element={<Home />} />
                    <Route path="/profile" element={<UserProfile />} />
                    <Route path="/search" element={<FormSearch />} />
                    <Route path="/analyze-document" element={<DocumentAnalyzer />} />
                    <Route path="/forms/:formId" element={<FormWizard />} />
                    <Route path="/quiz/:slug" element={<QuizTaker />} /> {/* New Quiz route */}
                    <Route path="*" element={<Navigate to="/" />} />
                </Routes>
            </main>
        </div>
    </Router>
  )
}

const Home = () => {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const checkAuth = async () => {
            try {
                const response = await fetch('http://localhost:8000/auth/profile/', {
                    credentials: 'include'
                });
                if (response.ok) {
                    const data = await response.json();
                    setUser(data);
                }
            } catch (err) {
                console.log("Not logged in");
            } finally {
                setLoading(false);
            }
        };
        checkAuth();
    }, []);

    const handleLogin = () => {
        window.location.href = 'http://localhost:8000/auth/login/';
    };

    return (
        <div style={{textAlign: 'center', marginTop: '4rem'}}>
            <h1 style={{fontSize: '3rem', marginBottom: '1rem', color: '#2c3e50'}}>AdultingOS V2</h1>
            <p style={{fontSize: '1.2rem', color: '#7f8c8d', marginBottom: '3rem'}}>
                Your AI-powered assistant for navigating Canadian government forms.
            </p>
            
            {loading ? (
                <p>Loading...</p>
            ) : user ? (
                <div className="dashboard-grid" style={{
                    display: 'grid', 
                    gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', 
                    gap: '2rem', 
                    marginBottom: '4rem',
                    maxWidth: '1000px',
                    margin: '0 auto'
                }}>
                    {/* Card 1: Assistant */}
                    <Link to="/analyze-document" style={{textDecoration: 'none'}}>
                        <div style={styles.dashboardCard}>
                            <div style={{fontSize: '3rem', marginBottom: '1rem'}}>📄</div>
                            <h3 style={{color: '#2c3e50', marginTop: 0}}>Smart Assistant</h3>
                            <p style={{color: '#7f8c8d'}}>Upload a form or ID to auto-fill your details instantly.</p>
                            <span style={styles.cardAction}>Launch Assistant &rarr;</span>
                        </div>
                    </Link>

                    {/* Card 2: Search */}
                    <Link to="/search" style={{textDecoration: 'none'}}>
                        <div style={styles.dashboardCard}>
                            <div style={{fontSize: '3rem', marginBottom: '1rem'}}>🔍</div>
                            <h3 style={{color: '#2c3e50', marginTop: 0}}>Browse Forms</h3>
                            <p style={{color: '#7f8c8d'}}>Search over 4,000+ Ontario government forms.</p>
                            <span style={{...styles.cardAction, color: '#3498db'}}>Search Now &rarr;</span>
                        </div>
                    </Link>

                    {/* Card 3: Quiz */}
                    <Link to="/quiz/passport-check" style={{textDecoration: 'none'}}>
                        <div style={styles.dashboardCard}>
                            <div style={{fontSize: '3rem', marginBottom: '1rem'}}>🧭</div>
                            <h3 style={{color: '#2c3e50', marginTop: 0}}>Form Discovery</h3>
                            <p style={{color: '#7f8c8d'}}>Don't know what you need? Take the quiz to find out.</p>
                            <span style={{...styles.cardAction, color: '#e67e22'}}>Start Quiz &rarr;</span>
                        </div>
                    </Link>

                    {/* Card 4: Profile */}
                    <Link to="/profile" style={{textDecoration: 'none'}}>
                        <div style={styles.dashboardCard}>
                            <div style={{fontSize: '3rem', marginBottom: '1rem'}}>👤</div>
                            <h3 style={{color: '#2c3e50', marginTop: 0}}>My Profile</h3>
                            <p style={{color: '#7f8c8d'}}>Manage your encrypted personal data and saved forms.</p>
                            <span style={{...styles.cardAction, color: '#8e44ad'}}>View Profile &rarr;</span>
                        </div>
                    </Link>
                </div>
            ) : (
                <div style={{
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    minHeight: '50vh'
                }}>
                    <div className="card" style={{
                        padding: '3rem', 
                        backgroundColor: '#fff', 
                        borderRadius: '16px', 
                        boxShadow: '0 10px 25px rgba(0,0,0,0.05)',
                        maxWidth: '400px',
                        width: '100%'
                    }}>
                        <h3 style={{marginTop: 0, fontSize: '1.5rem', color: '#2c3e50'}}>Welcome Back</h3>
                        <p style={{color: '#7f8c8d', marginBottom: '2rem'}}>Sign in to access your secure documents and personalized assistant.</p>
                        
                        <button 
                            onClick={handleLogin}
                            style={{
                                backgroundColor: '#4285F4', // Google Blue
                                color: 'white',
                                border: 'none',
                                padding: '1rem 2rem',
                                fontSize: '1.1rem',
                                borderRadius: '8px',
                                cursor: 'pointer',
                                width: '100%',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                gap: '10px',
                                fontWeight: '500'
                            }}
                        >
                            <span style={{backgroundColor: 'white', borderRadius: '4px', padding: '2px', display: 'flex'}}>
                                <img src="https://upload.wikimedia.org/wikipedia/commons/5/53/Google_%22G%22_Logo.svg" alt="G" width="18" height="18"/>
                            </span>
                            Login with Google
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}

const styles = {
    dashboardCard: {
        padding: '2rem', 
        border: '1px solid #eee', 
        borderRadius: '12px', 
        textAlign: 'center',
        backgroundColor: '#fff',
        boxShadow: '0 4px 6px rgba(0,0,0,0.05)',
        transition: 'transform 0.2s',
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        cursor: 'pointer'
    },
    cardAction: {
        display: 'inline-block',
        marginTop: '1.5rem',
        color: '#3498db',
        fontWeight: 'bold',
        fontSize: '1rem'
    }
};

const FeatureCard = ({ title, desc }) => (
    <div style={{padding: '1.5rem', border: '1px solid #eee', borderRadius: '8px', textAlign: 'left'}}>
        <h3 style={{color: '#2c3e50', marginTop: 0}}>{title}</h3>
        <p style={{color: '#7f8c8d', lineHeight: 1.6}}>{desc}</p>
    </div>
)

export default App