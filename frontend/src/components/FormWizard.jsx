import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';

const FormWizard = ({ formId }) => {
    const navigate = useNavigate();
    const { formId: paramFormId } = useParams();
    const actualFormId = formId || paramFormId;

    const [currentStep, setCurrentStep] = useState(0); // 0-indexed step
    const [formMetadata, setFormMetadata] = useState(null); // Full form metadata
    const [sectionData, setSectionData] = useState(null); // Data for current section
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [answers, setAnswers] = useState({}); // Stores user answers for all questions
    const [submissionId, setSubmissionId] = useState(null); // Track UserSubmission ID
    const [saving, setSaving] = useState(false); // For saving state

    const [aiFile, setAiFile] = useState(null); // File for AI analysis
    const [aiAnalyzing, setAiAnalyzing] = useState(false);
    const [aiError, setAiError] = useState(null);

    // --- Fetch Form Metadata and Submission ---
    useEffect(() => {
        if (!actualFormId) {
            setError("No form ID provided.");
            setLoading(false);
            return;
        }

        const fetchData = async () => {
            setLoading(true);
            setError(null);
            try {
                // 1. Fetch Form Metadata
                const formResponse = await fetch(`http://localhost:8000/api/forms/${actualFormId}/`);
                if (!formResponse.ok) {
                    throw new Error("Failed to fetch form metadata.");
                }
                const formMetaData = await formResponse.json();
                setFormMetadata(formMetaData);
                
                // 2. Fetch or Create Submission
                const submissionResponse = await fetch(`http://localhost:8000/api/submissions/?form__form_id=${actualFormId}`, {
                    credentials: 'include'
                });
                if (!submissionResponse.ok) {
                    throw new Error("Failed to fetch submissions.");
                }
                const submissions = await submissionResponse.json();

                let currentSubmissionId = null;
                let initialAnswers = {};

                if (submissions.length > 0) {
                    currentSubmissionId = submissions[0].id;
                    initialAnswers = submissions[0].data;
                    console.log("Loaded existing submission:", currentSubmissionId);
                } else {
                    const createResponse = await fetch(`http://localhost:8000/api/submissions/`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        credentials: 'include',
                        body: JSON.stringify({ form: formMetaData.id, data: {} })
                    });
                    if (!createResponse.ok) {
                        throw new Error("Failed to create new submission.");
                    }
                    const newSubmission = await createResponse.json();
                    currentSubmissionId = newSubmission.id;
                    console.log("Created new submission:", newSubmission.id);
                }
                setSubmissionId(currentSubmissionId);
                setAnswers(initialAnswers);

            } catch (err) {
                console.error("Error during initial data fetch:", err);
                setError("Could not load form or manage user submission.");
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, [actualFormId]);

    // --- Fetch Section Data for Current Step ---
    useEffect(() => {
        const fetchSectionData = async () => {
            if (!formMetadata || formMetadata.sections.length === 0) return;

            setLoading(true); // This loading state can be separate for sections
            setError(null);
            try {
                const sectionOrder = formMetadata.sections[currentStep].order; 
                const response = await fetch(`http://localhost:8000/api/forms/${actualFormId}/sections/${sectionOrder}/`);
                if (!response.ok) {
                    throw new Error("Failed to fetch section data.");
                }
                const data = await response.json();
                setSectionData(data);
            } catch (err) {
                console.error("Error fetching section data:", err);
                setError("Could not load section data.");
            } finally {
                setLoading(false); // Reset section loading
            }
        };
        fetchSectionData();
    }, [actualFormId, currentStep, formMetadata]);


    // --- Save Submission Function ---
    const handleSaveSubmission = async (currentAnswers) => {
        if (!submissionId) return; // Cannot save without a submission ID

        setSaving(true);
        try {
            const url = `http://localhost:8000/api/submissions/${submissionId}/`;
            const response = await fetch(url, {
                method: 'PATCH', // Use PATCH for partial updates
                headers: {
                    'Content-Type': 'application/json',
                },
                credentials: 'include',
                body: JSON.stringify({ data: currentAnswers })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || "Failed to save submission.");
            }
            console.log("Submission saved:", currentAnswers);
        } catch (err) {
            console.error("Error saving submission:", err);
            setError("Auto-save failed.");
        } finally {
            setSaving(false);
        }
    };


    const handleNext = async () => {
        await handleSaveSubmission(answers); // Ensure current step answers are saved
        if (formMetadata && currentStep < formMetadata.sections.length - 1) {
            setCurrentStep(prev => prev + 1);
        } else {
            alert("Form completed! Answers: " + JSON.stringify(answers, null, 2));
            // Navigate to a success page or documents page
        }
    };

    const handleBack = async () => {
        await handleSaveSubmission(answers); // Save before going back
        if (currentStep > 0) {
            setCurrentStep(prev => prev - 1);
        }
    };

    const handleAnswerChange = (questionIdentifier, value) => {
        setAnswers(prev => {
            const updatedAnswers = { ...prev, [questionIdentifier]: value };
            handleSaveSubmission(updatedAnswers); // Auto-save on every change
            return updatedAnswers;
        });
    };

    const handleFileChangeForAI = (e) => {
        setAiFile(e.target.files[0]);
        setAiError(null);
    };

    const handleAIAnalyze = async () => {
        if (!aiFile) {
            setAiError("Please select a file for AI analysis.");
            return;
        }
        if (!submissionId) {
            setAiError("Please log in to use AI analysis with form saving.");
            return;
        }

        setAiAnalyzing(true);
        setAiError(null);

        const formData = new FormData();
        formData.append('file', aiFile);

        try {
            const response = await fetch('http://localhost:8000/api/analyze-document/', {
                method: 'POST',
                body: formData,
                credentials: 'include'
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || "Failed AI analysis");
            }

            const data = await response.json();
            
            setAnswers(prev => {
                const updatedAnswers = { ...prev };
                data.fields.forEach(field => {
                    if (field.value) { 
                        updatedAnswers[field.key] = field.value;
                    }
                });
                handleSaveSubmission(updatedAnswers); // Save AI-prefilled answers
                return updatedAnswers;
            });
            alert("AI analysis complete! Fields pre-filled.");

        } catch (err) {
            console.error("AI Analysis Error:", err);
            setAiError(err.message);
        } finally {
            setAiAnalyzing(false);
        }
    };


    if (loading) return <div style={styles.container}>Loading form...</div>;
    if (error) return <div style={{ ...styles.container, color: 'red' }}>Error: {error}</div>;
    if (!formMetadata || !sectionData) return <div style={styles.container}>No form data available.</div>;

    const isFirstStep = currentStep === 0;
    const isLastStep = currentStep === formMetadata.sections.length - 1;

    return (
        <div style={styles.container}>
            {saving && <div style={styles.savingIndicator}>Saving...</div>}

            <h2 style={styles.formTitle}>{formMetadata.title}</h2>
            <p style={styles.formDescription}>{formMetadata.description}</p>

            <div style={styles.aiIntegration}>
                <h4 style={{marginBottom: '0.5em'}}>Pre-fill with AI</h4>
                <p style={{fontSize: '0.9em', color: '#7f8c8d'}}>Upload a document (e.g., T4 slip) to automatically fill fields in this form.</p>
                <input 
                    type="file" 
                    onChange={handleFileChangeForAI} 
                    accept=".pdf,.png,.jpg,.jpeg"
                    style={{...styles.questionInput, marginBottom: '1em'}}
                    disabled={aiAnalyzing}
                />
                <button 
                    onClick={handleAIAnalyze} 
                    disabled={aiAnalyzing || !aiFile || !submissionId} 
                    style={{
                        ...styles.navButton, 
                        backgroundColor: '#2ecc71',
                        opacity: (aiAnalyzing || !aiFile || !submissionId) ? 0.6 : 1,
                        width: '100%'
                    }}
                >
                    {aiAnalyzing ? 'Analyzing...' : 'Analyze Document & Pre-fill'}
                </button>
                {aiError && <div style={{color: 'red', marginTop: '1em', fontSize: '0.9em'}}>{aiError}</div>}
            </div>


            <div style={styles.sectionHeader}>
                <h3>{sectionData.title}</h3>
                <p style={styles.sectionDescription}>{sectionData.description}</p>
            </div>

            <div style={styles.questionsContainer}>
                {sectionData.questions.map(question => (
                    <div key={question.identifier} style={styles.questionGroup}>
                        <label style={styles.questionLabel}>{question.text} {question.is_required && <span style={{color: 'red'}}>*</span>}</label>
                        <input
                            type={question.field_type === 'date' ? 'date' : 'text'} 
                            value={answers[question.identifier] || ''}
                            onChange={(e) => handleAnswerChange(question.identifier, e.target.value)}
                            style={styles.questionInput}
                            placeholder={question.help_text}
                        />
                         <small style={{color: '#7f8c8d', fontSize: '0.8em'}}>{question.help_text}</small>
                    </div>
                ))}
            </div>

            <div style={styles.navigation}>
                <button onClick={handleBack} disabled={isFirstStep} style={styles.navButton}>
                    Back
                </button>
                <span style={styles.stepIndicator}>Step {currentStep + 1} of {formMetadata.sections.length}</span>
                <button onClick={handleNext} style={styles.navButton}>
                    {isLastStep ? 'Submit' : 'Next'}
                </button>
            </div>
        </div>
    );
};

const styles = {
    container: {
        position: 'relative', // For saving indicator positioning
        maxWidth: '800px',
        margin: '2rem auto',
        padding: '2rem',
        backgroundColor: '#fff',
        borderRadius: '8px',
        boxShadow: '0 2px 10px rgba(0,0,0,0.1)'
    },
    formTitle: {
        fontSize: '2em',
        color: '#2c3e50',
        marginBottom: '0.5em',
        textAlign: 'center'
    },
    formDescription: {
        fontSize: '1em',
        color: '#7f8c8d',
        marginBottom: '2em',
        textAlign: 'center'
    },
    sectionHeader: {
        borderBottom: '1px solid #eee',
        paddingBottom: '1em',
        marginBottom: '1.5em'
    },
    questionsContainer: {
        marginBottom: '2em'
    },
    questionGroup: {
        marginBottom: '1.5em'
    },
    questionLabel: {
        display: 'block',
        marginBottom: '0.5em',
        fontWeight: 'bold',
        color: '#34495e'
    },
    questionInput: {
        width: '100%',
        padding: '0.8em',
        border: '1px solid #ccc',
        borderRadius: '4px',
        fontSize: '1em'
    },
    navigation: {
        display: 'flex',
        justifyContent: 'space-between',
        marginTop: '2em',
        borderTop: '1px solid #eee',
        paddingTop: '1.5em'
    },
    navButton: {
        padding: '0.8em 1.5em',
        fontSize: '1em',
        fontWeight: 'bold',
        color: '#fff',
        backgroundColor: '#3498db',
        border: 'none',
        borderRadius: '4px',
        cursor: 'pointer',
        transition: 'background-color 0.2s'
    },
    stepIndicator: {
        fontSize: '1em',
        color: '#7f8c8d',
        alignSelf: 'center'
    },
    aiIntegration: {
        backgroundColor: '#f8f9fa',
        padding: '1.5em',
        borderRadius: '8px',
        border: '1px solid #e2e8f0',
        marginBottom: '2em',
        textAlign: 'center'
    },
    savingIndicator: {
        position: 'absolute',
        top: '10px',
        right: '10px',
        backgroundColor: '#f1c40f',
        color: '#fff',
        padding: '0.5em 1em',
        borderRadius: '4px',
        fontSize: '0.9em'
    }
};

export default FormWizard;
