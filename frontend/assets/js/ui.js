// ============================================
// UI UTILITIES
// ============================================

// Show Toast Notification
function showToast(message, type = 'info', duration = 3000) {
    const toastContainer = document.getElementById('toastContainer');

    if (!toastContainer) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span class="toast-message">${escapeHtml(message)}</span>
        <button class="close-btn" onclick="this.parentElement.remove();">✕</button>
    `;

    toastContainer.appendChild(toast);

    // Auto remove after duration
    setTimeout(() => {
        toast.remove();
    }, duration);
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    if (text === null || text === undefined) return '';
    const str = String(text);
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return str.replace(/[&<>"']/g, m => map[m]);
}

// Format date
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    try {
        const date = new Date(dateString);
        if (isNaN(date.getTime())) return 'N/A';
        return date.toLocaleDateString('en-IN', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
    } catch (e) {
        return 'N/A';
    }
}

// Format time
function formatTime(timeString) {
    if (!timeString) return 'N/A';
    try {
        const [hours, minutes] = timeString.split(':');
        const h = parseInt(hours) || 0;
        const m = minutes || '00';
        return `${h % 12 || 12}:${m} ${h >= 12 ? 'PM' : 'AM'}`;
    } catch (e) {
        return 'N/A';
    }
}

// Format display name
function formatName(firstName, lastName) {
    const first = firstName ? String(firstName).trim() : '';
    const last = lastName ? String(lastName).trim() : '';
    return (first + ' ' + last).trim() || 'Unknown';
}

// Format currency
function formatCurrency(amount) {
    if (!amount && amount !== 0) return '₹ 0';
    try {
        const num = parseFloat(amount);
        return isNaN(num) ? '₹ 0' : new Intl.NumberFormat('en-IN', {
            style: 'currency',
            currency: 'INR'
        }).format(num);
    } catch (e) {
        return '₹ 0';
    }
}

// Get status badge HTML
function getStatusBadge(status) {
    const badges = {
        'active': { class: 'badge-success', text: 'Active' },
        'inactive': { class: 'badge-danger', text: 'Inactive' },
        'suspended': { class: 'badge-warning', text: 'Suspended' },
        'pending': { class: 'badge-warning', text: 'Pending' },
        'approved': { class: 'badge-success', text: 'Approved' },
        'rejected': { class: 'badge-danger', text: 'Rejected' },
        'completed': { class: 'badge-success', text: 'Completed' },
        'dropped': { class: 'badge-danger', text: 'Dropped' },
        'present': { class: 'badge-success', text: 'Present' },
        'absent': { class: 'badge-danger', text: 'Absent' },
        'leave': { class: 'badge-warning', text: 'Leave' },
        'late': { class: 'badge-warning', text: 'Late' },
        'issued': { class: 'badge-info', text: 'Issued' },
        'returned': { class: 'badge-success', text: 'Returned' },
        'overdue': { class: 'badge-danger', text: 'Overdue' },
        'lost': { class: 'badge-danger', text: 'Lost' },
        'draft': { class: 'badge-info', text: 'Draft' },
        'published': { class: 'badge-success', text: 'Published' },
        'trial': { class: 'badge-info', text: 'Trial' },
        'expired': { class: 'badge-danger', text: 'Expired' },
        'paid': { class: 'badge-success', text: 'Paid' },
        'failed': { class: 'badge-danger', text: 'Failed' },
        'refunded': { class: 'badge-info', text: 'Refunded' },
    };

    // Handle null/undefined status
    if (!status) {
        return `<span class="badge badge-info">Unknown</span>`;
    }
    
    const statusLower = String(status).toLowerCase();
    const badge = badges[statusLower] || { class: 'badge-info', text: String(status) };
    return `<span class="badge ${badge.class}">${badge.text}</span>`;
}

// Get grade color
function getGradeColor(grade) {
    const colors = {
        'A+': '#16a34a',
        'A': '#16a34a',
        'B': '#3b82f6',
        'C': '#f59e0b',
        'D': '#f97316',
        'F': '#dc2626'
    };
    return colors[String(grade).toUpperCase()] || '#64748b';
}

// Create card HTML
function createCard(title, content, footer = '') {
    return `
        <div class="card">
            ${title ? `<div class="card-header"><h3>${escapeHtml(String(title))}</h3></div>` : ''}
            <div class="card-body">
                ${content}
            </div>
            ${footer ? `<div class="card-footer">${footer}</div>` : ''}
        </div>
    `;
}

// Create stat card HTML
function createStatCard(label, value, type = 'primary') {
    return `
        <div class="stat-card ${type}">
            <div class="stat-label">${escapeHtml(String(label))}</div>
            <div class="stat-value">${value || 'N/A'}</div>
        </div>
    `;
}

// Create course card HTML
function createCourseCard(course) {
    return `
        <div class="course-card" data-course-id="${course.id}">
            <div class="course-header">
                <div class="header-main">
                    <div class="course-title">${escapeHtml(course.name)}</div>
                    <div class="course-code">${escapeHtml(course.code)}</div>
                </div>
                <div class="course-badge">${escapeHtml(course.level)}</div>
            </div>
            <div class="course-body">
                <div class="course-details">
                    <div class="info-item">
                        <span class="label">Annual Fee:</span>
                        <span class="value">${formatCurrency(course.annual_fee)}</span>
                    </div>
                </div>
                <div class="course-actions">
                    <button class="btn btn-primary btn-block" onclick="viewCourseDetail('${course.id}')">
                        View Details
                    </button>
                </div>
            </div>
        </div>
    `;
}

// Create book card HTML
function createBookCard(book) {
    return `
        <div class="book-card" data-book-id="${book.id}">
            <div class="book-cover">
                <span class="book-icon">📖</span>
            </div>
            <div class="book-body">
                <div class="book-header">
                    <div class="book-title">${escapeHtml(book.title)}</div>
                    <div class="book-author">by ${escapeHtml(book.author)}</div>
                </div>
                <div class="book-meta">
                    <div class="info-item">
                        <span class="label">Available:</span>
                        <span class="value ${book.available_copies > 0 ? 'text-success' : 'text-danger'}">${book.available_copies} copies</span>
                    </div>
                </div>
                <div class="book-actions">
                    <button class="btn btn-primary btn-block" onclick="issueBook('${book.id}')" ${book.available_copies === 0 ? 'disabled' : ''}>
                        ${book.available_copies > 0 ? 'Issue Book' : 'Out of Stock'}
                    </button>
                </div>
            </div>
        </div>
    `;
}

// Create issued book card HTML
function createIssuedBookCard(issue) {
    const isReturned = (issue.status || '').toLowerCase() === 'returned';

    return `
        <div class="book-card" data-issue-id="${issue.id}">
            <div class="book-cover">
                📖
            </div>
            <div class="book-body">
                <div class="book-title">${escapeHtml(issue.book_title)}</div>
                <div class="book-info">
                    <strong>Author:</strong> ${escapeHtml(issue.book_author)}
                </div>
                <div class="book-info">
                    <strong>Status:</strong> ${getStatusBadge(issue.status || 'issued')}
                </div>
                <div class="book-info">
                    <strong>Due:</strong> ${formatDate(issue.due_date)}
                </div>
                ${!isReturned ? `
                <button class="btn btn-warning btn-sm" onclick="returnBook('${issue.book_id}')">
                    Return Book
                </button>
                ` : ''}
            </div>
        </div>
    `;
}

// Create empty state HTML
function createEmptyState(icon, title, message) {
    return `
        <div class="empty-state">
            <div class="empty-icon">${icon}</div>
            <div class="empty-title">${escapeHtml(title)}</div>
            <div class="empty-message">${escapeHtml(message)}</div>
        </div>
    `;
}

// Create table row HTML
function createTableRow(data) {
    return `<td>${data}</td>`;
}

// Format percentage
function formatPercentage(value) {
    if (!value && value !== 0) return 'N/A';
    const num = parseFloat(value);
    return isNaN(num) ? 'N/A' : `${num.toFixed(1)}%`;
}

// Format attendance status
function getAttendanceStatus(status) {
    const statuses = {
        'present': '✓ Present',
        'absent': '✗ Absent',
        'leave': '~ Leave',
        'late': '⟳ Late'
    };
    return statuses[status] || status;
}

// Confirm dialog
function showConfirmDialog(message) {
    return new Promise((resolve) => {
        const confirmed = confirm(message);
        resolve(confirmed);
    });
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Get role display text
function getRoleDisplayText(role) {
    const roles = {
        'student': 'Student',
        'teacher': 'Teacher',
        'parent': 'Parent',
        'admin': 'Administrator'
    };
    return roles[role] || role;
}

// Create advanced table HTML with actions
function createDataTable(headers, data, actions = []) {
    let html = `
    <div class="table-container">
        <table class="data-table">
            <thead>
                <tr>`;

    headers.forEach(h => {
        html += `<th>${escapeHtml(h)}</th>`;
    });

    if (actions.length > 0) {
        html += `<th class="text-right">Actions</th>`;
    }

    html += `</tr></thead><tbody>`;

    if (data.length === 0) {
        html += `<tr><td colspan="${headers.length + (actions.length > 0 ? 1 : 0)}" class="text-center py-4">No records found.</td></tr>`;
    } else {
        data.forEach((row, index) => {
            html += `<tr>`;
            row.forEach(cell => {
                html += `<td>${cell !== null && cell !== void 0 ? cell : ''}</td>`;
            });

            if (actions.length > 0) {
                html += `<td class="text-right"><div class="btn-group">`;
                actions.forEach(action => {
                    const btnClass = action.type === 'delete' ? 'btn-danger' :
                        action.type === 'edit' ? 'btn-primary' : 'btn-secondary';
                    const icon = action.type === 'delete' ? '🗑️' :
                        action.type === 'edit' ? '✏️' : '👁️';

                    html += `<button class="btn ${btnClass} btn-xs" title="${action.label}" 
                             onclick="${action.onClick}(${index})">${icon}</button>`;
                });
                html += `</div></td>`;
            }
            html += `</tr>`;
        });
    }

    html += `</tbody></table></div>`;
    return html;
}

// Show Reusable Modal
function showModal(title, content, footer = '') {
    // Check if modal container exists, if not create it
    let modal = document.getElementById('appModal');
    if (!modal) {
        modal = document.createElement('div');
        modal.id = 'appModal';
        modal.className = 'modal';
        document.body.appendChild(modal);
    }

    modal.innerHTML = `
        <div class="modal-dialog">
            <div class="modal-header">
                <h3>${escapeHtml(title)}</h3>
                <button class="modal-close" onclick="closeModal()">✕</button>
            </div>
            <div class="modal-body">
                ${content}
            </div>
            ${footer ? `<div class="modal-footer">${footer}</div>` : ''}
        </div>
    `;

    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeModal() {
    const modal = document.getElementById('appModal');
    if (modal) {
        modal.classList.remove('active');
        document.body.style.overflow = 'auto';
    }
}

// Debounce function for search
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Create reusable form HTML
function createForm(fields, submitLabel = 'Submit', id = 'dynamicForm') {
    let html = `<form id="${id}" class="dynamic-form">`;

    fields.forEach(field => {
        const required = field.required ? 'required' : '';
        const placeholder = field.placeholder || '';
        const value = field.value !== undefined ? field.value : '';
        const helpText = field.helpText ? `<small class="form-help">${field.helpText}</small>` : '';
        const hiddenClass = field.conditional ? 'conditional-field hidden' : '';
        const dataAttr = field.conditional ? `data-condition-field="${field.conditional.field}" data-condition-value="${field.conditional.value}"` : '';

        html += `<div class="form-group ${hiddenClass}" ${dataAttr}>`;
        if (field.type !== 'hidden') {
            html += `<label for="${field.id}">${escapeHtml(field.label)} ${field.required ? '<span class="required">*</span>' : ''}</label>`;
        }

        switch (field.type) {
            case 'select':
                html += `<select id="${field.id}" name="${field.name}" ${required} class="form-control" onchange="handleFormConditionalFields(this)">`;
                if (field.options) {
                    field.options.forEach(opt => {
                        const selected = opt.value === value ? 'selected' : '';
                        html += `<option value="${opt.value}" ${selected}>${escapeHtml(opt.label)}</option>`;
                    });
                }
                html += `</select>`;
                break;
            case 'textarea':
                html += `<textarea id="${field.id}" name="${field.name}" ${required} placeholder="${placeholder}" rows="${field.rows || 3}" class="form-control">${escapeHtml(value)}</textarea>`;
                break;
            case 'hidden':
                html += `<input type="hidden" id="${field.id}" name="${field.name}" value="${value}">`;
                break;
            case 'checkbox':
                html += `
                <div class="checkbox-group">
                    <input type="checkbox" id="${field.id}" name="${field.name}" ${field.checked ? 'checked' : ''} ${required}>
                    <label class="checkbox-label" for="${field.id}">${escapeHtml(field.placeholder || '')}</label>
                </div>`;
                break;
            default:
                html += `<input type="${field.type || 'text'}" id="${field.id}" name="${field.name}" value="${value}" ${required} placeholder="${placeholder}" class="form-control">`;
        }

        html += `${helpText}</div>`;
    });

    html += `
        <div class="form-actions mt-3">
            <button type="submit" class="btn btn-primary">${submitLabel}</button>
            <button type="button" class="btn btn-secondary" onclick="closeModal()">Cancel</button>
        </div>
    </form>`;

    return html;
}

// Handle conditional fields in forms
function handleFormConditionalFields(selectElement) {
    const form = selectElement.closest('form');
    const fieldName = selectElement.name;
    const value = selectElement.value;

    form.querySelectorAll('.conditional-field').forEach(field => {
        const conditionField = field.getAttribute('data-condition-field');
        const conditionValue = field.getAttribute('data-condition-value');

        if (conditionField === fieldName) {
            if (conditionValue === value || (conditionValue === 'not_empty' && value !== '')) {
                field.classList.remove('hidden');
                field.querySelectorAll('input, select, textarea').forEach(el => el.disabled = false);
            } else {
                field.classList.add('hidden');
                field.querySelectorAll('input, select, textarea').forEach(el => el.disabled = true);
            }
        }
    });
}

// Compatibility wrapper for components that still use createTable
function createTable(headers, data) {
    return createDataTable(headers, data);
}

// Toggle sidebar on mobile
function toggleSidebar() {
    const sidebar = document.querySelector('.sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    sidebar?.classList.toggle('active');
    overlay?.classList.toggle('active');
}

// Hide sidebar on navigation
function hideSidebarOnNavigate() {
    if (window.innerWidth < 1024) {
        document.querySelector('.sidebar')?.classList.remove('active');
        document.getElementById('sidebarOverlay')?.classList.remove('active');
    }
}
