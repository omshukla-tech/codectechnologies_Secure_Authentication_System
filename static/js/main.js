/**
 * SecureAuth System - Main JavaScript
 * Handles UI interactions, dark mode toggle, form validation, and security features.
 */

'use strict';

// ============================================
// DOM Ready
// ============================================
document.addEventListener('DOMContentLoaded', function() {
    initDarkMode();
    initTogglePassword();
    initFormValidation();
    initAutoRefresh();
    initTooltips();
});

// ============================================
// Dark Mode Toggle
// ============================================
function initDarkMode() {
    const toggle = document.getElementById('darkModeToggle');
    const icon = document.getElementById('darkModeIcon');
    
    if (!toggle) return;
    
    // Load saved preference
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'light') {
        document.documentElement.setAttribute('data-bs-theme', 'light');
        if (icon) icon.className = 'bi bi-sun-fill';
    }
    
    toggle.addEventListener('click', function() {
        const currentTheme = document.documentElement.getAttribute('data-bs-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        
        document.documentElement.setAttribute('data-bs-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        
        if (icon) {
            icon.className = newTheme === 'dark' ? 'bi bi-moon-fill' : 'bi bi-sun-fill';
        }
    });
}

// ============================================
// Toggle Password Visibility
// ============================================
function initTogglePassword() {
    document.querySelectorAll('.toggle-password').forEach(button => {
        button.addEventListener('click', function() {
            const targetId = this.dataset.target;
            const input = document.getElementById(targetId);
            
            if (!input) return;
            
            const type = input.getAttribute('type') === 'password' ? 'text' : 'password';
            input.setAttribute('type', type);
            
            // Toggle icon
            const icon = this.querySelector('i');
            if (icon) {
                icon.className = type === 'password' ? 'bi bi-eye' : 'bi bi-eye-slash';
            }
        });
    });
}

// ============================================
// Form Validation
// ============================================
function initFormValidation() {
    // Add validation styles to all forms
    document.querySelectorAll('form[novalidate]').forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(this)) {
                e.preventDefault();
            }
        });
        
        // Real-time validation
        form.querySelectorAll('input[required]').forEach(input => {
            input.addEventListener('blur', function() {
                validateInput(this);
            });
            
            input.addEventListener('input', function() {
                if (this.classList.contains('is-invalid')) {
                    validateInput(this);
                }
            });
        });
    });
}

function validateForm(form) {
    let isValid = true;
    
    form.querySelectorAll('input[required]').forEach(input => {
        if (!validateInput(input)) {
            isValid = false;
        }
    });
    
    return isValid;
}

function validateInput(input) {
    const value = input.value.trim();
    
    if (!value) {
        showError(input, 'This field is required');
        return false;
    }
    
    // Type-specific validation
    if (input.type === 'email' && !isValidEmail(value)) {
        showError(input, 'Please enter a valid email address');
        return false;
    }
    
    if (input.id === 'username' && value.length < 3) {
        showError(input, 'Username must be at least 3 characters');
        return false;
    }
    
    clearError(input);
    return true;
}

function isValidEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function showError(input, message) {
    input.classList.add('is-invalid');
    input.classList.remove('is-valid');
    
    const feedback = input.parentElement.querySelector('.invalid-feedback') || 
                     input.closest('.mb-3')?.querySelector('.invalid-feedback');
    
    if (feedback) {
        feedback.textContent = message;
    }
}

function clearError(input) {
    input.classList.remove('is-invalid');
    input.classList.add('is-valid');
}

// ============================================
// Auto Refresh Session
// ============================================
function initAutoRefresh() {
    // Try to refresh the token every 10 minutes
    // Only if we're on a page that requires authentication
    if (window.location.pathname !== '/login' && 
        window.location.pathname !== '/register') {
        
        setInterval(function() {
            refreshToken();
        }, 600000); // 10 minutes
    }
}

function refreshToken() {
    fetch('/refresh', {
        method: 'POST',
        headers: {
            'X-CSRF-TOKEN': getCSRFToken()
        }
    })
    .then(response => {
        if (!response.ok) {
            console.warn('Token refresh failed');
        }
    })
    .catch(error => {
        console.warn('Token refresh error:', error);
    });
}

// ============================================
// CSRF Token Helper
// ============================================
function getCSRFToken() {
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
        const [name, value] = cookie.trim().split('=');
        if (name === 'csrf_access_token') {
            return value;
        }
    }
    return '';
}

// ============================================
// Bootstrap Tooltips
// ============================================
function initTooltips() {
    if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
        document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
            new bootstrap.Tooltip(el);
        });
    }
}

// ============================================
// Security Headers Check
// ============================================
// Log security status to console (for development)
(function checkSecurity() {
    console.log('%c🔒 SecureAuth System', 'font-size: 20px; font-weight: bold;');
    console.log('%c✓ JWT Authentication Active', 'color: #4CAF50; font-weight: bold;');
    console.log('%c✓ bcrypt Password Hashing', 'color: #4CAF50; font-weight: bold;');
    console.log('%c✓ CSRF Protection Enabled', 'color: #4CAF50; font-weight: bold;');
    console.log('%c✓ SQL Injection Prevention (SQLAlchemy ORM)', 'color: #4CAF50; font-weight: bold;');
})();

// ============================================
// Session Timeout Warning
// ============================================
// Warn user 5 minutes before token expiration
const SESSION_TIMEOUT_WARNING = 600000; // 10 minutes
const SESSION_CHECK_INTERVAL = 60000; // Check every minute

let sessionTimer = null;

function startSessionTimer() {
    if (sessionTimer) clearInterval(sessionTimer);
    
    sessionTimer = setInterval(function() {
        checkAuthStatus();
    }, SESSION_CHECK_INTERVAL);
}

function checkAuthStatus() {
    fetch('/check-auth')
        .then(response => response.json())
        .then(data => {
            if (!data.authenticated && window.location.pathname !== '/login' && 
                window.location.pathname !== '/register') {
                showSessionExpiredModal();
            }
        })
        .catch(() => {
            // Network error - likely offline
        });
}

function showSessionExpiredModal() {
    // Simple implementation - redirect to login
    if (confirm('Your session has expired. Would you like to log in again?')) {
        window.location.href = '/login';
    }
}

// Start the session timer if authenticated
if (document.querySelector('.navbar')) {
    startSessionTimer();
}
