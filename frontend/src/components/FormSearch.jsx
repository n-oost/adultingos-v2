import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

const FormSearch = () => {
    const [searchTerm, setSearchTerm] = useState("");
    const [quizzes, setQuizzes] = useState([]);
    const [loading, setLoading] = useState(false);
    const [hasSearched, setHasSearched] = useState(false);
    const [includeFrench, setIncludeFrench] = useState(false); // New state for French forms

    // Debounce search to avoid hitting API on every keystroke
    useEffect(() => {
        const delayDebounceFn = setTimeout(() => {
            if (searchTerm) {
                searchQuizzes();
            } else {
                setQuizzes([]);
                setHasSearched(false);
            }
        }, 500);

        return () => clearTimeout(delayDebounceFn);
    }, [searchTerm]);

    // Re-fetch when includeFrench changes
    useEffect(() => {
        if (searchTerm) {
            searchQuizzes();
        }
    }, [includeFrench]);

    const searchQuizzes = async () => {
        setLoading(true);
        try {
            let url = `http://localhost:8000/api/quizzes/?search=${encodeURIComponent(searchTerm)}`;
            if (includeFrench) {
                url += `&include_french=true`;
            }
            const response = await fetch(url);
            if (response.ok) {
                const data = await response.json();
                setQuizzes(data.results || data); // Handle pagination or list
                setHasSearched(true);
            }
        } catch (error) {
            console.error("Search failed", error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div style={styles.container}>
            <h2 style={{textAlign: 'center', color: '#2c3e50'}}>Find Your Form & Check Eligibility</h2>
            <div style={styles.searchBox}>
                <input
                    type="text"
                    placeholder="Search for English forms (e.g. 'Passport', 'Health', 'Business')..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    style={styles.input}
                />
            </div>
            
            <div style={styles.checkboxContainer}>
                <input 
                    type="checkbox" 
                    id="includeFrench" 
                    checked={includeFrench} 
                    onChange={(e) => setIncludeFrench(e.target.checked)} 
                    style={styles.checkbox}
                />
                <label htmlFor="includeFrench" style={styles.checkboxLabel}>Include French Forms</label>
            </div>

            {loading && <p style={{textAlign: 'center', color: '#7f8c8d'}}>Searching...</p>}

            {!loading && hasSearched && quizzes.length === 0 && (
                <p style={{textAlign: 'center', color: '#7f8c8d'}}>No quizzes found matching "{searchTerm}".</p>
            )}

            <div style={styles.resultsGrid}>
                {quizzes.map(quiz => (
                    <div key={quiz.id} style={styles.card}>
                        <h4 style={styles.cardTitle}>{quiz.title}</h4>
                        <p style={styles.cardDesc}>{quiz.description ? quiz.description.substring(0, 150) + '...' : 'No description available.'}</p>
                        
                        <div style={styles.actions}>
                            <Link to={`/quiz/${quiz.slug}`} style={styles.btnPrimary}>
                                Start Eligibility Quiz
                            </Link>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

const styles = {
    container: {
        maxWidth: '900px',
        margin: '2rem auto',
    },
    searchBox: {
        marginBottom: '1rem', // Adjusted margin
        display: 'flex',
        justifyContent: 'center'
    },
    input: {
        width: '100%',
        maxWidth: '500px',
        padding: '1rem',
        fontSize: '1.1rem',
        border: '2px solid #ddd',
        borderRadius: '50px',
        outline: 'none',
        transition: 'border-color 0.2s'
    },
    checkboxContainer: {
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        marginBottom: '2rem',
        gap: '0.5rem'
    },
    checkbox: {
        // Basic styling for checkbox, can be enhanced with CSS
        transform: 'scale(1.2)'
    },
    checkboxLabel: {
        fontSize: '1rem',
        color: '#555'
    },
    resultsGrid: {
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
        gap: '1.5rem'
    },
    card: {
        backgroundColor: '#fff',
        border: '1px solid #eee',
        borderRadius: '12px',
        padding: '1.5rem',
        boxShadow: '0 4px 6px rgba(0,0,0,0.05)',
        display: 'flex',
        flexDirection: 'column'
    },
    cardTitle: {
        margin: '0 0 0.5rem 0',
        color: '#2c3e50',
        fontSize: '1.1rem'
    },
    cardDesc: {
        fontSize: '0.9rem',
        color: '#7f8c8d',
        flexGrow: 1,
        marginBottom: '1.5rem'
    },
    actions: {
        display: 'flex',
        gap: '0.5rem',
        marginTop: 'auto'
    },
    btnPrimary: {
        flex: 1,
        padding: '0.6rem',
        backgroundColor: '#3498db',
        color: 'white',
        textAlign: 'center',
        borderRadius: '6px',
        textDecoration: 'none',
        fontSize: '0.9rem',
        fontWeight: '500'
    }
};

export default FormSearch;
