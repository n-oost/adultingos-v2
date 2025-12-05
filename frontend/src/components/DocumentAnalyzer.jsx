import React, { useState } from 'react';

const DocumentAnalyzer = () => {
    const [file, setFile] = useState(null);
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setError(null);
        setResult(null);
    };

    const handleAnalyze = async () => {
        if (!file) {
            setError("Please select a file first.");
            return;
        }

        setLoading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            // TODO: Replace hardcoded URL with environment variable
            const response = await fetch('http://localhost:8000/api/analyze-document/', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || "Failed to analyze document");
            }

            const data = await response.json();
            setResult(data);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="analyzer-container" style={styles.container}>
            <h2 style={styles.title}>AI Document Analyzer</h2>
            
            <div style={styles.inputGroup}>
                <input 
                    type="file" 
                    onChange={handleFileChange} 
                    accept=".pdf,.png,.jpg,.jpeg"
                    style={styles.input}
                />
            </div>

            <button 
                onClick={handleAnalyze} 
                disabled={loading || !file}
                style={{
                    ...styles.button,
                    opacity: (loading || !file) ? 0.6 : 1,
                    cursor: (loading || !file) ? 'not-allowed' : 'pointer'
                }}
            >
                {loading ? 'Analyzing...' : 'Analyze Document'}
            </button>

            {error && (
                <div style={styles.error}>
                    <strong>Error:</strong> {error}
                </div>
            )}

            {result && (
                <div style={styles.resultContainer}>
                    <h3>Analysis Results:</h3>
                    <pre style={styles.pre}>{result.text}</pre>
                </div>
            )}
        </div>
    );
};

const styles = {
    container: {
        maxWidth: '600px',
        margin: '2rem auto',
        padding: '2rem',
        borderRadius: '8px',
        boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        backgroundColor: '#fff',
        textAlign: 'left',
        color: '#333'
    },
    title: {
        marginTop: 0,
        marginBottom: '1.5rem',
        fontSize: '1.5rem',
        color: '#2c3e50'
    },
    inputGroup: {
        marginBottom: '1rem'
    },
    input: {
        display: 'block',
        width: '100%',
        padding: '0.5rem',
        border: '1px solid #ddd',
        borderRadius: '4px'
    },
    button: {
        backgroundColor: '#3498db',
        color: 'white',
        border: 'none',
        padding: '0.75rem 1.5rem',
        fontSize: '1rem',
        borderRadius: '4px',
        width: '100%',
        transition: 'background-color 0.2s'
    },
    error: {
        marginTop: '1rem',
        padding: '0.75rem',
        backgroundColor: '#fde8e8',
        color: '#c0392b',
        borderRadius: '4px',
        border: '1px solid #fbd5d5'
    },
    resultContainer: {
        marginTop: '2rem',
        padding: '1rem',
        backgroundColor: '#f8f9fa',
        borderRadius: '4px',
        border: '1px solid #e9ecef'
    },
    pre: {
        whiteSpace: 'pre-wrap',
        wordWrap: 'break-word',
        fontSize: '0.9rem',
        fontFamily: 'monospace',
        color: '#2c3e50'
    }
};

export default DocumentAnalyzer;
