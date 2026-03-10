// ============================================
// ADMIN AUTHENTICATION & PERMISSION CHECK
// ============================================

/**
 * Check if current user is admin
 * Redirects to dashboard if not
 */
function requireAdminAccess(userRole) {
    if (userRole !== 'admin') {
        showToast('Access denied. Admin privileges required.', 'error');
        setTimeout(() => {
            navigateToPage('dashboard');
        }, 500);
        return false;
    }
    return true;
}

/**
 * Check if user has required role
 * @param {string} userRole - Current user role
 * @param {string[]} allowedRoles - Array of allowed roles
 */
function hasRequiredRole(userRole, allowedRoles = []) {
    return allowedRoles.includes(userRole) || userRole === 'admin';
}

/**
 * Check if current user can perform admin action
 * Shows confirmation dialog for destructive operations
 */
async function confirmAdminAction(action, itemName) {
    return await showConfirmDialog(
        `Are you sure you want to ${action} "${itemName}"? This action cannot be undone.`
    );
}

// ============================================
// ADMIN FORM VALIDATION
// ============================================

/**
 * Validate user creation form
 */
function validateUserForm(data) {
    const errors = {};
    
    // Username validation
    if (!data.username || data.username.trim().length < 3) {
        errors.username = 'Username must be at least 3 characters long';
    }
    if (!/^[a-zA-Z0-9_.-]+$/.test(data.username)) {
        errors.username = 'Username can only contain letters, numbers, underscores, dots, and hyphens';
    }
    
    // Email validation
    if (!data.email || !validateEmail(data.email)) {
        errors.email = 'Please enter a valid email address';
    }
    
    // Password validation (for new users)
    if (data.password) {
        if (data.password.length < 8) {
            errors.password = 'Password must be at least 8 characters long';
        }
        if (!/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/.test(data.password)) {
            errors.password = 'Password must contain uppercase, lowercase, and numbers';
        }
    }
    
    // Role validation
    if (!data.role || !['student', 'teacher', 'parent', 'admin', 'accountant', 'librarian'].includes(data.role)) {
        errors.role = 'Please select a valid role';
    }
    
    return errors;
}

/**
 * Validate course creation form
 */
function validateCourseForm(data) {
    const errors = {};
    
    if (!data.code || data.code.trim().length < 2) {
        errors.code = 'Course code is required';
    }
    
    if (!data.name || data.name.trim().length < 3) {
        errors.name = 'Course name must be at least 3 characters';
    }
    
    if (!data.level) {
        errors.level = 'Please select a course level';
    }
    
    if (!data.medium) {
        errors.medium = 'Please select course medium';
    }
    
    const annualFee = parseFloat(data.annual_fee || 0);
    if (isNaN(annualFee) || annualFee < 0) {
        errors.annual_fee = 'Annual fee must be a valid positive number';
    }
    
    const totalSeats = parseInt(data.total_seats || 0);
    if (isNaN(totalSeats) || totalSeats <= 0) {
        errors.total_seats = 'Total seats must be at least 1';
    }
    
    return errors;
}

/**
 * Validate book addition form
 */
function validateBookForm(data) {
    const errors = {};
    
    if (!data.book_code || data.book_code.trim().length < 2) {
        errors.book_code = 'Book code is required';
    }
    
    if (!data.title || data.title.trim().length < 3) {
        errors.title = 'Book title must be at least 3 characters';
    }
    
    if (!data.author || data.author.trim().length < 2) {
        errors.author = 'Author name is required';
    }
    
    const totalCopies = parseInt(data.total_copies || 0);
    if (isNaN(totalCopies) || totalCopies <= 0) {
        errors.total_copies = 'Total copies must be at least 1';
    }
    
    return errors;
}

/**
 * Validate general form data
 */
function validateFormData(data, requiredFields) {
    const errors = {};
    
    requiredFields.forEach(field => {
        if (!data[field] || String(data[field]).trim() === '') {
            errors[field] = `${field.replace(/_/g, ' ')} is required`;
        }
    });
    
    return errors;
}

/**
 * Helper function to validate email format
 */
function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

/**
 * Display form validation errors
 */
function showFormErrors(errors, containerId = null) {
    if (Object.keys(errors).length === 0) {
        return;
    }
    
    // Show toast with first error
    const firstError = Object.values(errors)[0];
    showToast(firstError, 'error');
    
    // If container provided, display inline errors
    if (containerId) {
        const container = document.getElementById(containerId);
        if (container) {
            Object.keys(errors).forEach(fieldName => {
                const input = container.querySelector(`[name="${fieldName}"]`);
                if (input) {
                    input.classList.add('error');
                    const errorDiv = document.createElement('div');
                    errorDiv.className = 'form-error';
                    errorDiv.textContent = errors[fieldName];
                    input.parentElement.appendChild(errorDiv);
                }
            });
        }
    }
}

/**
 * Clear form error styling
 */
function clearFormErrors(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        container.querySelectorAll('.error').forEach(el => {
            el.classList.remove('error');
        });
        container.querySelectorAll('.form-error').forEach(el => {
            el.remove();
        });
    }
}

// ============================================
// ADMIN API ERROR HANDLING
// ============================================

/**
 * Handle API errors with user-friendly messages
 */
function handleAdminAPIError(error, context = '') {
    let message = 'An error occurred.';
    
    if (error.response?.status === 403) {
        message = 'You do not have permission to perform this action.';
    } else if (error.response?.status === 404) {
        message = 'The requested resource was not found.';
    } else if (error.response?.status === 400) {
        message = error.response?.data?.error || error.response?.data?.message || 'Invalid request.';
    } else if (error.response?.status === 409) {
        message = 'This resource already exists.';
    } else if (error.response?.status >= 500) {
        message = 'Server error. Please try again later.';
    } else {
        message = error.message || message;
    }
    
    error(`${context} ${error.message}:`, error);
    return message;
}

/**
 * Validate API response structure
 */
function validateAPIResponse(response, requiredFields = []) {
    if (!response) {
        throw new Error('Empty response received from server');
    }
    
    const missingFields = requiredFields.filter(field => !(field in response));
    if (missingFields.length > 0) {
        throw new Error(`Invalid response structure. Missing fields: ${missingFields.join(', ')}`);
    }
    
    return true;
}

// ============================================
// ADMIN DIALOG HELPERS
// ============================================

/**
 * Show confirmation dialog for admin actions
 */
async function showConfirmDialog(message) {
    return confirm(message);
}

/**
 * Show admin action modal with form validation
 */
function showAdminModal(title, formHtml, onSubmit) {
    showModal(title, formHtml);
    
    const form = document.querySelector('form');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());
            
            try {
                API.showLoading();
                await onSubmit(data);
                showToast('Action completed successfully', 'success');
                closeModal();
            } catch (err) {
                const message = handleAdminAPIError(err, 'Admin action failed:');
                showToast(message, 'error');
            } finally {
                API.hideLoading();
            }
        });
    }
}

// ============================================
// DEBUG/MONITORING HELPERS
// ============================================

/**
 * Log admin action for audit trail
 */
function logAdminAction(action, resourceType, resourceId, details = {}) {
    const user = Auth.getCurrentUser();
    const logEntry = {
        timestamp: new Date().toISOString(),
        action,
        resourceType,
        resourceId,
        userId: user?.id,
        userName: user?.username,
        details
    };
    
    // Log to console in development
    if (typeof console !== 'undefined') {
        log('Admin Action:', logEntry);
    }
    
    // In production, could send to backend audit logging service
}

/**
 * Check admin access and log
 */
function checkAdminAccessAndLog(action, resourceType = 'resource') {
    const user = Auth.getCurrentUser();
    const hasAccess = user?.role === 'admin';
    
    logAdminAction('ACCESS_CHECK', resourceType, null, {
        action,
        hasAccess,
        requestedRole: 'admin',
        userRole: user?.role
    });
    
    return hasAccess;
}
