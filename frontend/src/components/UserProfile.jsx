import React, { useState, useEffect } from 'react';

const UserProfile = () => {
    const [profile, setProfile] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isEditing, setIsEditing] = useState(false);
    const [formData, setFormData] = useState({});

    const fetchProfile = async () => {
        try {
            setLoading(true);
            const response = await fetch('http://localhost:8000/auth/profile/', {
                credentials: 'include' // Important for session cookies
            });

            if (response.status === 403) {
                setProfile(null); // Not logged in
                setLoading(false);
                return;
            }

            if (!response.ok) {
                throw new Error("Failed to fetch profile");
            }

            const data = await response.json();
            setProfile(data);
            setFormData(data);
        } catch (err) {
            console.error(err);
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchProfile();
    }, []);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: value
        }));
    };

    const handleSave = async () => {
        try {
            const response = await fetch('http://localhost:8000/auth/profile/', {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json',
                },
                credentials: 'include',
                body: JSON.stringify(formData)
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                // If it's a Django DRF error, it's usually an object of field errors
                if (typeof errorData === 'object' && Object.keys(errorData).length > 0) {
                     const messages = Object.entries(errorData)
                        .map(([field, msgs]) => `${field}: ${Array.isArray(msgs) ? msgs.join(' ') : msgs}`)
                        .join('\n');
                     throw new Error(`Validation failed:\n${messages}`);
                }
                throw new Error("Failed to update profile");
            }

            const updatedProfile = await response.json();
            setProfile(updatedProfile);
            setIsEditing(false);
            alert("Profile updated successfully!");
        } catch (err) {
            alert(err.message);
        }
    };

    if (loading) return <div>Loading profile...</div>;

    if (!profile) {
        return (
            <div style={styles.container}>
                <p>Please log in to view your profile.</p>
            </div>
        );
    }

    return (
        <div style={styles.container}>
            <div style={styles.header}>
                <h2 style={{margin: 0}}>User Profile</h2>
                <button 
                    onClick={() => isEditing ? handleSave() : setIsEditing(true)}
                    style={isEditing ? styles.saveButton : styles.editButton}
                >
                    {isEditing ? 'Save Changes' : 'Edit Profile'}
                </button>
            </div>

            <div style={styles.grid}>
                <div style={styles.field}>
                    <label style={styles.label}>Email</label>
                    <input 
                        style={styles.input} 
                        value={profile.email} 
                        disabled 
                    />
                </div>
                
                {/* Name Fields */}
                <div style={styles.field}>
                    <label style={styles.label}>First Name</label>
                    <input 
                        name="first_name"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.first_name : profile.first_name}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>
                <div style={styles.field}>
                    <label style={styles.label}>Last Name</label>
                    <input 
                        name="last_name"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.last_name : profile.last_name}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>

                {/* Contact Info */}
                <div style={styles.field}>
                    <label style={styles.label}>Phone Number</label>
                    <input 
                        name="phone_number"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.phone_number : profile.phone_number}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>
                <div style={styles.field}>
                    <label style={styles.label}>Date of Birth</label>
                    <input 
                        name="date_of_birth"
                        type="date"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.date_of_birth : profile.date_of_birth}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>

                {/* Address */}
                <div style={{...styles.field, gridColumn: 'span 2'}}>
                    <label style={styles.label}>Address</label>
                    <input 
                        name="address"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.address : profile.address}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>
                
                <div style={styles.field}>
                    <label style={styles.label}>City</label>
                    <input 
                        name="city"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.city : profile.city}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>
                <div style={styles.field}>
                    <label style={styles.label}>Province</label>
                    <input 
                        name="province"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.province : profile.province}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>
                <div style={styles.field}>
                    <label style={styles.label}>Postal Code</label>
                    <input 
                        name="postal_code"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.postal_code : profile.postal_code}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>
                <div style={styles.field}>
                    <label style={styles.label}>Country</label>
                    <input 
                        name="country"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.country : profile.country}
                        onChange={handleChange}
                        disabled={!isEditing}
                    />
                </div>

                {/* Sensitive */}
                <div style={styles.field}>
                    <label style={styles.label}>Social Insurance Number</label>
                    <input 
                        name="social_insurance_number"
                        type="password"
                        style={isEditing ? styles.input : styles.inputDisabled} 
                        value={isEditing ? formData.social_insurance_number : (profile.social_insurance_number ? '********' : '')}
                        onChange={handleChange}
                        disabled={!isEditing}
                        placeholder={isEditing ? "Enter SIN" : ""}
                    />
                </div>
            </div>
        </div>
    );
};

const styles = {
    container: {
        maxWidth: '700px',
        margin: '2rem auto',
        padding: '2rem',
        backgroundColor: '#fff',
        borderRadius: '12px',
        boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
        textAlign: 'left',
        color: '#333'
    },
    header: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '2rem',
        borderBottom: '1px solid #eee',
        paddingBottom: '1rem'
    },
    grid: {
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: '1.5rem'
    },
    field: {
        display: 'flex',
        flexDirection: 'column'
    },
    label: {
        fontSize: '0.85rem',
        fontWeight: '600',
        color: '#666',
        marginBottom: '0.5rem'
    },
    input: {
        padding: '0.6rem',
        borderRadius: '6px',
        border: '1px solid #ccc',
        fontSize: '1rem'
    },
    inputDisabled: {
        padding: '0.6rem',
        borderRadius: '6px',
        border: '1px solid #eee',
        fontSize: '1rem',
        backgroundColor: '#f9f9f9',
        color: '#555'
    },
    editButton: {
        padding: '0.5rem 1rem',
        backgroundColor: '#3498db',
        color: 'white',
        border: 'none',
        borderRadius: '6px',
        cursor: 'pointer'
    },
    saveButton: {
        padding: '0.5rem 1rem',
        backgroundColor: '#2ecc71',
        color: 'white',
        border: 'none',
        borderRadius: '6px',
        cursor: 'pointer'
    }
};

export default UserProfile;
