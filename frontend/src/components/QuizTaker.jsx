import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';

const QuizTaker = () => {
    const { slug } = useParams();
    const [quiz, setQuiz] = useState(null);
    const [currentQuestionId, setCurrentQuestionId] = useState(null);
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchQuiz = async () => {
            try {
                const response = await fetch(`http://localhost:8000/api/quizzes/${slug}/`);
                if (!response.ok) throw new Error("Quiz not found");
                const data = await response.json();
                setQuiz(data);
                
                // Find starting question
                const startQ = data.questions.find(q => q.is_starting_question);
                if (startQ) {
                    setCurrentQuestionId(startQ.id);
                } else if (data.questions.length > 0) {
                    setCurrentQuestionId(data.questions[0].id);
                }
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };
        fetchQuiz();
    }, [slug]);

    const handleChoice = (choice) => {
        if (choice.recommended_form) {
            setResult(choice.recommended_form);
            return;
        }

        if (choice.next_question) {
            setCurrentQuestionId(choice.next_question);
        } else {
            // Dead end
            setResult({ title: "No specific form recommended based on these answers." });
        }
    };

    if (loading) return <div style={styles.container}>Loading quiz...</div>;
    if (error) return <div style={styles.container}>Error: {error}</div>;
    if (!quiz) return <div style={styles.container}>Quiz not found.</div>;

    // Result View
    if (result) {
        return (
            <div style={styles.container}>
                <h2 style={styles.title}>Recommendation</h2>
                <div style={styles.resultCard}>
                    <h3 style={{marginTop: 0}}>{result.title}</h3>
                    <p>{result.description || "Based on your answers, this is the form you need."}</p>
                    
                    {result.form_id ? (
                        <Link to={`/analyze-document?form=${result.form_id}`} style={styles.actionButton}>
                            Start Application
                        </Link>
                    ) : (
                        <button onClick={() => window.location.reload()} style={styles.secondaryButton}>
                            Start Over
                        </button>
                    )}
                </div>
            </div>
        );
    }

    // Question View
    const currentQuestion = quiz.questions.find(q => q.id === currentQuestionId);

    if (!currentQuestion) return <div style={styles.container}>Question not found.</div>;

    return (
        <div style={styles.container}>
            <div style={styles.progressBar}>
                <small>{quiz.title}</small>
            </div>
            
            <h2 style={styles.questionText}>{currentQuestion.text}</h2>
            
            <div style={styles.choicesContainer}>
                {currentQuestion.choices.map(choice => (
                    <button 
                        key={choice.id} 
                        onClick={() => handleChoice(choice)}
                        style={styles.choiceButton}
                    >
                        {choice.text}
                    </button>
                ))}
            </div>
        </div>
    );
};

const styles = {
    container: {
        maxWidth: '600px',
        margin: '4rem auto',
        textAlign: 'center',
        padding: '2rem',
        borderRadius: '12px',
        backgroundColor: '#fff',
        boxShadow: '0 10px 25px rgba(0,0,0,0.05)',
        color: '#333'
    },
    title: {
        color: '#2c3e50',
        marginBottom: '2rem'
    },
    questionText: {
        fontSize: '1.8rem',
        color: '#2c3e50',
        marginBottom: '3rem',
        fontWeight: '600'
    },
    choicesContainer: {
        display: 'flex',
        flexDirection: 'column',
        gap: '1rem',
        maxWidth: '400px',
        margin: '0 auto'
    },
    choiceButton: {
        padding: '1.2rem 2rem',
        fontSize: '1.1rem',
        backgroundColor: '#fff',
        border: '2px solid #e0e0e0',
        borderRadius: '8px',
        cursor: 'pointer',
        transition: 'all 0.2s ease',
        fontWeight: '500',
        color: '#333'
    },
    resultCard: {
        padding: '2rem',
        backgroundColor: '#f0f9ff',
        borderRadius: '8px',
        border: '1px solid #bae6fd',
        color: '#333'
    },
    actionButton: {
        display: 'inline-block',
        marginTop: '1.5rem',
        padding: '1rem 2rem',
        backgroundColor: '#2ecc71',
        color: 'white',
        textDecoration: 'none',
        borderRadius: '6px',
        fontWeight: 'bold',
        fontSize: '1.1rem'
    },
    secondaryButton: {
        marginTop: '1.5rem',
        padding: '0.8rem 1.5rem',
        backgroundColor: '#95a5a6',
        color: 'white',
        border: 'none',
        borderRadius: '6px',
        cursor: 'pointer'
    },
    progressBar: {
        marginBottom: '2rem',
        color: '#95a5a6',
        textTransform: 'uppercase',
        letterSpacing: '1px',
        fontSize: '0.8rem'
    }
};

export default QuizTaker;
