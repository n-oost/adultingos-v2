import React, { useState } from 'react';

const DocumentAnalyzer = () => {
    const [file, setFile] = useState(null);
    const [result, setResult] = useState(null);
    const [formValues, setFormValues] = useState({}); // Track current form values
    const [loading, setLoading] = useState(false);
    const [generating, setGenerating] = useState(false);
    const [error, setError] = useState(null);

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setError(null);
        setResult(null);
        setFormValues({});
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
            
            // Initialize form values from analysis result
            const initialValues = {};
            if (data.fields) {
                data.fields.forEach(field => {
                    initialValues[field.key] = field.value;
                });
            }
            setFormValues(initialValues);

        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleInputChange = (key, value) => {
        setFormValues(prev => ({
            ...prev,
            [key]: value
        }));
    };

    const handleGeneratePDF = async () => {
        if (!file || !result) return;

        setGenerating(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);
        formData.append('fields', JSON.stringify(formValues));

        try {
            const response = await fetch('http://localhost:8000/api/generate-pdf/', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                throw new Error("Failed to generate PDF");
            }

            // Handle blob response for download
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `filled_${file.name}`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

        } catch (err) {
            console.error(err);
            setError("Failed to generate PDF. Ensure the uploaded file is a valid fillable PDF.");
        } finally {
            setGenerating(false);
        }
    };

    return (
        <div className="analyzer-container" style={styles.container}>
            <h2 style={styles.title}>Smart Form Filler</h2>
            <p style={styles.subtitle}>Upload a document to analyze and auto-fill.</p>

            <div style={styles.inputGroup}>
                <label htmlFor="file-upload" style={styles.label}>Upload Document (PDF/Image):</label>
                <input 
                    id="file-upload"
                    type="file" 
                    onChange={handleFileChange} 
                    accept=".pdf,.png,.jpg,.jpeg"
                    style={styles.input}
                    disabled={loading || generating}
                />
            </div>

            <button 
                onClick={handleAnalyze} 
                disabled={loading || !file || generating}
                style={{
                    ...styles.button,
                    opacity: (loading || !file || generating) ? 0.6 : 1,
                    cursor: (loading || !file || generating) ? 'not-allowed' : 'pointer'
                }}
            >
                {loading ? 'Analyzing...' : 'Analyze & Auto-fill'}
            </button>

            {error && (
                <div style={styles.error}>
                    <strong>Error:</strong> {error}
                </div>
            )}

            {result && (
                <div style={styles.resultContainer}>
                    <div style={styles.summaryBox}>
                        <h3 style={styles.heading}>Summary</h3>
                        <p>{result.summary}</p>
                    </div>

                    <h3 style={styles.heading}>Form Fields</h3>
                    {result.fields && result.fields.length > 0 ? (
                        <form onSubmit={(e) => e.preventDefault()}>
                            {result.fields.map((field, index) => (
                                <div key={index} style={styles.fieldGroup}>
                                    <label style={styles.fieldLabel}>
                                        {field.label}
                                        {field.status === 'filled' && <span style={styles.badge}>Auto-filled</span>}
                                    </label>
                                    <input 
                                        type="text" 
                                        value={formValues[field.key] || ''} 
                                        onChange={(e) => handleInputChange(field.key, e.target.value)}
                                        placeholder={`Enter ${field.label}`}
                                        style={{
                                            ...styles.fieldInput,
                                            borderColor: field.status === 'filled' ? '#2ecc71' : '#ddd',
                                            backgroundColor: field.status === 'filled' ? '#f0fff4' : '#fff'
                                        }}
                                    />
                                    <small style={{fontSize: '0.75rem', color: '#aaa'}}>{field.key}</small>
                                </div>
                            ))}
                            
                            <div style={{marginTop: '2rem'}}>
                                <button 
                                    onClick={handleGeneratePDF}
                                    disabled={generating}
                                    style={{
                                        ...styles.button,
                                        backgroundColor: '#27ae60',
                                        opacity: generating ? 0.7 : 1
                                    }}
                                >
                                    {generating ? 'Generating PDF...' : 'Download Filled PDF'}
                                </button>
                            </div>
                        </form>
                    ) : (
                        <p>No specific fields detected.</p>
                    )}
                    
                    <details style={{marginTop: '2rem'}}>
                        <summary style={{cursor: 'pointer', color: '#888'}}>View Raw Extracted Text</summary>
                        <pre style={styles.pre}>{result.raw_text}</pre>
                    </details>
                </div>
            )}
        </div>
    );
};

const styles = {
    container: {
        maxWidth: '700px',
        margin: '2rem auto',
        padding: '2.5rem',
        borderRadius: '12px',
        boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
        backgroundColor: '#fff',
        textAlign: 'left',
        color: '#333',
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
    },
    title: {
        marginTop: 0,
        marginBottom: '0.5rem',
        fontSize: '1.8rem',
        color: '#1a202c'
    },
    subtitle: {
        color: '#718096',
        marginBottom: '2rem'
    },
    label: {
        display: 'block',
        marginBottom: '0.5rem',
        fontWeight: '600',
        color: '#4a5568'
    },
    inputGroup: {
        marginBottom: '1.5rem'
    },
    input: {
        display: 'block',
        width: '100%',
        padding: '0.75rem',
        border: '1px solid #cbd5e0',
        borderRadius: '6px',
        fontSize: '1rem'
    },
    button: {
        backgroundColor: '#3182ce',
        color: 'white',
        border: 'none',
        padding: '1rem 2rem',
        fontSize: '1rem',
        fontWeight: '600',
        borderRadius: '6px',
        width: '100%',
        transition: 'background-color 0.2s',
        cursor: 'pointer'
    },
    error: {
        marginTop: '1rem',
        padding: '1rem',
        backgroundColor: '#fff5f5',
        color: '#c53030',
        borderRadius: '6px',
        border: '1px solid #feb2b2'
    },
    resultContainer: {
        marginTop: '2.5rem',
        borderTop: '1px solid #e2e8f0',
        paddingTop: '2rem'
    },
    summaryBox: {
        backgroundColor: '#ebf8ff',
        padding: '1.5rem',
        borderRadius: '8px',
        marginBottom: '2rem',
        border: '1px solid #bee3f8'
    },
    heading: {
        fontSize: '1.2rem',
        color: '#2d3748',
        marginBottom: '1rem',
        borderBottom: '2px solid #edf2f7',
        paddingBottom: '0.5rem'
    },
    fieldGroup: {
        marginBottom: '1.2rem'
    },
    fieldLabel: {
        display: 'block',
        marginBottom: '0.4rem',
        fontSize: '0.95rem',
        fontWeight: '500',
        color: '#4a5568',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center'
    },
    fieldInput: {
        display: 'block',
        width: '100%',
        padding: '0.6rem',
        border: '1px solid #cbd5e0',
        borderRadius: '4px',
        fontSize: '1rem'
    },
    badge: {
        backgroundColor: '#c6f6d5',
        color: '#22543d',
        fontSize: '0.75rem',
        padding: '0.2rem 0.5rem',
        borderRadius: '12px',
        fontWeight: 'bold'
    },
    pre: {
        whiteSpace: 'pre-wrap',
        wordWrap: 'break-word',
        fontSize: '0.85rem',
        fontFamily: 'SFMono-Regular, Consolas, "Liberation Mono", Menlo, monospace',
        color: '#4a5568',
        backgroundColor: '#f7fafc',
        padding: '1rem',
        borderRadius: '6px',
        marginTop: '0.5rem'
    }
};

export default DocumentAnalyzer;