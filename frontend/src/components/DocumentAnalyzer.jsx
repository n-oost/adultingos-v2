import React, { useState } from 'react';

const DocumentAnalyzer = () => {
    const [file, setFile] = useState(null);
    const [result, setResult] = useState(null);
    const [formValues, setFormValues] = useState({}); 
    const [validationErrors, setValidationErrors] = useState({});
    const [loading, setLoading] = useState(false);
    const [generating, setGenerating] = useState(false);
    const [error, setError] = useState(null);

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setError(null);
        setResult(null);
        setFormValues({});
        setValidationErrors({});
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

    const validateField = (key, value, label) => {
        let errorMsg = "";
        const lowerKey = key.toLowerCase();
        const lowerLabel = label ? label.toLowerCase() : "";

        // Basic Validation Rules
        if (lowerKey.includes('sin') || lowerLabel.includes('social insurance')) {
            const cleanSIN = value.replace(/\D/g, '');
            if (value && cleanSIN.length !== 9) {
                errorMsg = "SIN must be exactly 9 digits.";
            }
        }
        
        if (lowerKey.includes('date') || lowerLabel.includes('date') || lowerLabel.includes('dob')) {
            if (value && !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
                 errorMsg = "Use YYYY-MM-DD format.";
            }
        }

        if (lowerKey.includes('phone') || lowerLabel.includes('phone')) {
             const cleanPhone = value.replace(/\D/g, '');
             if (value && cleanPhone.length < 10) {
                 errorMsg = "Phone number seems too short.";
             }
        }
        
        if (lowerKey.includes('email') || lowerLabel.includes('email')) {
            if (value && !/\S+@\S+\.\S+/.test(value)) {
                errorMsg = "Invalid email format.";
            }
        }

        return errorMsg;
    };

    const handleInputChange = (key, value, label) => {
        setFormValues(prev => ({
            ...prev,
            [key]: value
        }));
        
        const errorMsg = validateField(key, value, label);
        setValidationErrors(prev => ({
            ...prev,
            [key]: errorMsg
        }));
    };

    const handleGeneratePDF = async () => {
        if (!file || !result) return;

        // Check for remaining validation errors before submitting
        const hasErrors = Object.values(validationErrors).some(msg => msg !== "");
        if (hasErrors) {
            setError("Please fix validation errors before generating PDF.");
            return;
        }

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

    const handleSaveToProfile = async () => {
        // Check for remaining validation errors before submitting
        const hasErrors = Object.values(validationErrors).some(msg => msg !== "");
        if (hasErrors) {
            setError("Please fix validation errors before saving to profile.");
            return;
        }

        setLoading(true);
        setError(null);

        try {
            // Map formValues to Profile fields
            const profileData = {
                first_name: formValues['first_name'],
                last_name: formValues['last_name'],
                date_of_birth: formValues['date_of_birth'],
                phone_number: formValues['phone_number'],
                address: formValues['address'],
                city: formValues['city'],
                province: formValues['province'],
                postal_code: formValues['postal_code'],
                country: formValues['country'],
                social_insurance_number: formValues['social_insurance_number']
            };

            // Remove undefined/empty keys
            Object.keys(profileData).forEach(key => {
                if (!profileData[key]) delete profileData[key];
            });

            const response = await fetch('http://localhost:8000/auth/profile/', {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json',
                },
                credentials: 'include', // Send cookies
                body: JSON.stringify(profileData)
            });

            if (response.status === 403) {
                throw new Error("You must be logged in to save to profile.");
            }

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                // If it's a Django DRF error, it's usually an object of field errors
                if (typeof errorData === 'object' && Object.keys(errorData).length > 0) {
                     const messages = Object.entries(errorData)
                        .map(([field, msgs]) => `${field}: ${Array.isArray(msgs) ? msgs.join(' ') : msgs}`)
                        .join('\n');
                     throw new Error(`Validation failed:\n${messages}`);
                }
                throw new Error("Failed to update profile.");
            }

            alert("Profile updated successfully!");
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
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
                                        onChange={(e) => handleInputChange(field.key, e.target.value, field.label)}
                                        placeholder={`Enter ${field.label}`}
                                        style={{
                                            ...styles.fieldInput,
                                            borderColor: validationErrors[field.key] ? '#e74c3c' : (field.status === 'filled' ? '#2ecc71' : '#cbd5e0'),
                                            backgroundColor: field.status === 'filled' ? '#f0fff4' : '#fff'
                                        }}
                                    />
                                    {validationErrors[field.key] && (
                                        <div style={styles.validationError}>{validationErrors[field.key]}</div>
                                    )}
                                    <small style={{fontSize: '0.75rem', color: '#aaa'}}>{field.key}</small>
                                </div>
                            ))}
                            
                            <div style={{marginTop: '2rem', display: 'flex', gap: '1rem'}}>
                                <button 
                                    onClick={handleGeneratePDF}
                                    disabled={generating}
                                    style={{
                                        ...styles.button,
                                        backgroundColor: '#27ae60',
                                        opacity: generating ? 0.7 : 1,
                                        flex: 1
                                    }}
                                >
                                    {generating ? 'Generating PDF...' : 'Download Filled PDF'}
                                </button>
                                <button 
                                    onClick={handleSaveToProfile}
                                    disabled={loading}
                                    style={{
                                        ...styles.button,
                                        backgroundColor: '#8e44ad',
                                        opacity: loading ? 0.7 : 1,
                                        flex: 1
                                    }}
                                >
                                    Save to Profile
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
        fontSize: '1rem',
        color: '#333' // Ensure text is dark against light background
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
    },
    validationError: {
        color: '#e74c3c',
        fontSize: '0.8rem',
        marginTop: '0.25rem',
        fontWeight: '500'
    }
};

export default DocumentAnalyzer;
