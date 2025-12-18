import React, { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { getCookie } from '../utils';

const DocumentAnalyzer = () => {
    const location = useLocation();
    const queryParams = new URLSearchParams(location.search);
    const targetFormId = queryParams.get('form');

    const [file, setFile] = useState(null);
    const [targetForm, setTargetForm] = useState(null); 
    const [result, setResult] = useState(null);
    const [formValues, setFormValues] = useState({}); 
    const [validationErrors, setValidationErrors] = useState({});
    const [loading, setLoading] = useState(false);
    const [generating, setGenerating] = useState(false);
    const [error, setError] = useState(null);
    const [showPreview, setShowPreview] = useState(false); // New state for PDF preview

    // Fetch Target Form Metadata
    useEffect(() => {
        if (targetFormId) {
            const fetchForm = async () => {
                try {
                    const response = await fetch(`http://localhost:8000/api/forms/${targetFormId}/`);
                    if (response.ok) {
                        const data = await response.json();
                        setTargetForm(data);
                        // Initialize formValues
                        const initial = {};
                        data.sections.forEach(sec => {
                            sec.questions.forEach(q => {
                                initial[q.identifier] = "";
                            });
                        });
                        setFormValues(initial);
                        
                        setResult({
                            summary: `Application for ${data.title}`,
                            // We still flatten for the "AI Result" view consistency, 
                            // but we could render sections differently if we wanted.
                            fields: data.sections.flatMap(sec => sec.questions.map(q => ({
                                label: q.text,
                                key: q.identifier,
                                status: 'empty',
                                section: sec.title // Track section for grouping
                            })))
                        });
                    }
                } catch (err) {
                    console.error("Failed to load form template", err);
                }
            };
            fetchForm();
        }
    }, [targetFormId]);

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setError(null);
        if (!targetFormId) {
            setResult(null);
            setFormValues({});
            setValidationErrors({});
        }
    };

    const handleAnalyze = async () => {
        if (!file && !targetFormId) {
            setError("Please select a file first.");
            return;
        }

        setLoading(true);
        setError(null);

        if (file) {
            const formData = new FormData();
            formData.append('file', file);

            try {
                const response = await fetch('http://localhost:8000/api/analyze-document/', {
                    method: 'POST',
                    body: formData,
                    credentials: 'include'
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.error || "Failed to analyze document");
                }

                const data = await response.json();
                
                if (targetFormId && result) {
                    const mergedValues = { ...formValues };
                    data.fields.forEach(field => {
                        if (field.value) {
                             mergedValues[field.key] = field.value;
                        }
                    });
                    setFormValues(mergedValues);
                    alert("Document analyzed! Form updated with extracted data.");
                } else {
                    setResult(data);
                    const initialValues = {};
                    if (data.fields) {
                        data.fields.forEach(field => {
                            initialValues[field.key] = field.value;
                        });
                    }
                    setFormValues(initialValues);
                }

            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        } else if (targetFormId) {
            try {
                 const response = await fetch('http://localhost:8000/auth/profile/', { credentials: 'include' });
                 if (response.ok) {
                     const profile = await response.json();
                     const newValues = { ...formValues };
                     
                     const mapping = {
                         'surname': profile.last_name,
                         'given_names': profile.first_name,
                         'first_name': profile.first_name,
                         'last_name': profile.last_name,
                         'dob': profile.date_of_birth,
                         'date_of_birth': profile.date_of_birth,
                         'phone': profile.phone_number,
                         'phone_number': profile.phone_number,
                         'email': profile.email,
                         'address': profile.address,
                         'current_address': profile.address,
                         'city': profile.city,
                         'province': profile.province,
                         'postal_code': profile.postal_code,
                         'country': profile.country,
                         'sin': profile.social_insurance_number,
                         'social_insurance_number': profile.social_insurance_number
                     };

                     let filledCount = 0;
                     Object.keys(newValues).forEach(key => {
                         if (mapping[key]) {
                             newValues[key] = mapping[key];
                             filledCount++;
                         }
                     });
                     setFormValues(newValues);
                     alert(`Auto-filled ${filledCount} fields from your profile.`);
                 } else {
                     alert("Please log in to auto-fill from profile.");
                 }
            } catch (err) {
                console.error(err);
            } finally {
                setLoading(false);
            }
        }
    };

    const validateField = (key, value, label) => {
        let errorMsg = "";
        const lowerKey = key.toLowerCase();
        const lowerLabel = label ? label.toLowerCase() : "";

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
        if ((!file && !targetFormId) || !result) return;

        const hasErrors = Object.values(validationErrors).some(msg => msg !== "");
        if (hasErrors) {
            setError("Please fix validation errors before generating PDF.");
            return;
        }

        setGenerating(true);
        setError(null);

        const formData = new FormData();
        formData.append('fields', JSON.stringify(formValues));
        
        if (file) {
            formData.append('file', file);
        } else if (targetFormId) {
            formData.append('form_id', targetFormId);
        }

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
            a.download = targetFormId ? `${targetFormId}_filled.pdf` : `filled_${file ? file.name : 'document'}.pdf`;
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
        const hasErrors = Object.values(validationErrors).some(msg => msg !== "");
        if (hasErrors) {
            setError("Please fix validation errors before saving to profile.");
            return;
        }

        setLoading(true);
        setError(null);

        try {
            const profileData = {
                first_name: formValues['first_name'] || formValues['given_names'],
                last_name: formValues['last_name'] || formValues['surname'],
                date_of_birth: formValues['date_of_birth'] || formValues['dob'],
                phone_number: formValues['phone_number'] || formValues['phone'],
                address: formValues['address'] || formValues['current_address'],
                city: formValues['city'],
                province: formValues['province'],
                postal_code: formValues['postal_code'],
                country: formValues['country'],
                social_insurance_number: formValues['social_insurance_number'] || formValues['sin']
            };

            Object.keys(profileData).forEach(key => {
                if (!profileData[key]) delete profileData[key];
            });

            const csrftoken = getCookie('csrftoken');
            const response = await fetch('http://localhost:8000/auth/profile/', {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken,
                },
                credentials: 'include',
                body: JSON.stringify(profileData)
            });

            if (response.status === 403) {
                throw new Error("You must be logged in to save to profile.");
            }

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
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
            <div style={styles.headerRow}>
                <h2 style={styles.title}>{targetForm ? `Apply for ${targetForm.title}` : 'Smart Form Filler'}</h2>
                {targetForm && targetForm.pdf_template && (
                    <button onClick={() => setShowPreview(!showPreview)} style={styles.previewButton}>
                        {showPreview ? 'Hide Preview' : '👁️ Preview Form'}
                    </button>
                )}
            </div>
            
            {showPreview && targetForm && (
                <div style={styles.previewContainer}>
                    <iframe 
                        src={targetForm.pdf_template} 
                        style={styles.iframe}
                        title="Form Preview"
                    />
                </div>
            )}

            <p style={styles.subtitle}>
                {targetForm 
                    ? "We've loaded the official form. Auto-fill it from your profile or upload a document." 
                    : "Upload a document to analyze and auto-fill."}
            </p>

            <div style={styles.inputGroup}>
                <label htmlFor="file-upload" style={styles.label}>
                    {targetForm ? "Optional: Upload ID/Document to help fill" : "Upload Document (PDF/Image):"}
                </label>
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
                disabled={loading || (!file && !targetFormId) || generating}
                style={{
                    ...styles.button,
                    opacity: (loading || (!file && !targetFormId) || generating) ? 0.6 : 1,
                    cursor: (loading || (!file && !targetFormId) || generating) ? 'not-allowed' : 'pointer'
                }}
            >
                {loading ? 'Processing...' : (targetFormId && !file ? 'Auto-fill from Profile' : 'Analyze & Auto-fill')}
            </button>

            {error && (
                <div style={styles.error}>
                    <strong>Error:</strong> {error}
                </div>
            )}

            {result && (
                <div style={styles.resultContainer}>
                    {targetForm && targetForm.sections && (
                        <div style={styles.summaryBox}>
                            <h3 style={styles.heading}>Form Guide</h3>
                            {targetForm.sections.map(sec => (
                                <div key={sec.id} style={{marginBottom: '1rem'}}>
                                    <strong style={{color: '#2c3e50'}}>{sec.title}</strong>
                                    <p style={{margin: '0.2rem 0', fontSize: '0.9rem', color: '#7f8c8d'}}>{sec.description || "No specific instructions."}</p>
                                </div>
                            ))}
                        </div>
                    )}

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
                                            borderColor: validationErrors[field.key] ? '#e74c3c' : (field.value ? '#2ecc71' : '#cbd5e0'),
                                            backgroundColor: field.value ? '#f0fff4' : '#fff'
                                        }}
                                    />
                                    {validationErrors[field.key] && (
                                        <div style={styles.validationError}>{validationErrors[field.key]}</div>
                                    )}
                                    {field.section && <small style={{fontSize: '0.75rem', color: '#3498db', display: 'block', marginTop: '4px'}}>{field.section}</small>}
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
    headerRow: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '0.5rem'
    },
    title: {
        marginTop: 0,
        marginBottom: 0,
        fontSize: '1.8rem',
        color: '#1a202c'
    },
    previewButton: {
        backgroundColor: '#edf2f7',
        color: '#2d3748',
        border: 'none',
        padding: '0.5rem 1rem',
        borderRadius: '6px',
        cursor: 'pointer',
        fontWeight: '600',
        fontSize: '0.9rem'
    },
    previewContainer: {
        marginBottom: '2rem',
        border: '1px solid #e2e8f0',
        borderRadius: '8px',
        overflow: 'hidden',
        height: '500px'
    },
    iframe: {
        width: '100%',
        height: '100%',
        border: 'none'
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
        color: '#333'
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
