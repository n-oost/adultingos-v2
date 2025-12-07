import React from 'react';
import { Link, useNavigate } from 'react-router-dom';

const Navbar = () => {
    const navigate = useNavigate();

    const handleLogin = () => {
        window.location.href = 'http://localhost:8000/auth/login/';
    };

    const handleLogout = async () => {
        try {
            await fetch('http://localhost:8000/auth/logout/', {
                credentials: 'include'
            });
            // Force reload or navigate to clear state
            window.location.href = '/'; 
        } catch (error) {
            console.error("Logout failed", error);
        }
    };

    return (
        <nav style={styles.nav}>
            <div style={styles.logo}>
                <Link to="/" style={styles.logoLink}>AdultingOS</Link>
            </div>
            <ul style={styles.links}>
                <li><Link to="/" style={styles.link}>Home</Link></li>
                <li><Link to="/documents" style={styles.link}>Assistant</Link></li>
                <li><Link to="/profile" style={styles.link}>Profile</Link></li>
            </ul>
            <div style={styles.auth}>
                {/* Placeholder for dynamic auth state - for now just show both or toggle based on parent prop */}
                <button onClick={handleLogout} style={styles.button}>Logout</button>
            </div>
        </nav>
    );
};

const styles = {
    nav: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: '1rem 2rem',
        backgroundColor: '#2c3e50',
        color: '#ecf0f1',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
    },
    logo: {
        fontSize: '1.5rem',
        fontWeight: 'bold',
    },
    logoLink: {
        textDecoration: 'none',
        color: '#ecf0f1'
    },
    links: {
        display: 'flex',
        listStyle: 'none',
        gap: '2rem',
        margin: 0,
        padding: 0
    },
    link: {
        textDecoration: 'none',
        color: '#bdc3c7',
        fontSize: '1rem',
        transition: 'color 0.3s'
    },
    auth: {
        display: 'flex',
        gap: '1rem'
    },
    button: {
        padding: '0.5rem 1rem',
        backgroundColor: 'transparent',
        border: '1px solid #bdc3c7',
        color: '#bdc3c7',
        borderRadius: '4px',
        cursor: 'pointer'
    }
};

export default Navbar;
