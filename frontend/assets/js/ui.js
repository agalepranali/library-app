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
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Format time
function formatTime(timeString) {
    const [hours, minutes] = timeString.split(':');
    return `${parseInt(hours) % 12 || 12}:${minutes} ${parseInt(hours) >= 12 ? 'PM' : 'AM'}`;
}

// Format display name
function formatName(firstName, lastName) {
    return `${firstName} ${lastName}`.trim();
}

// Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(amount);
}

// Get status badge HTML
function getStatusBadge(status) {
    const badges = {
        'active': { class: 'badge-success', text: 'Active' },
        'pending': { class: 'badge-warning', text: 'Pending' },
        'approved': { class: 'badge-success', text: 'Approved' },
        'rejected': { class: 'badge-danger', text: 'Rejected' },
        'completed': { class: 'badge-success', text: 'Completed' },
        'present': { class: 'badge-success', text: 'Present' },
        'absent': { class: 'badge-danger', text: 'Absent' },
        'leave': { class: 'badge-warning', text: 'Leave' },
        'issued': { class: 'badge-info', text: 'Issued' },
        'returned': { class: 'badge-success', text: 'Returned' },
    };

    const badge = badges[status.toLowerCase()] || { class: 'badge-info', text: status };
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
    return colors[grade] || '#64748b';
}

// Create card HTML
function createCard(title, content, footer = '') {
    return `
        <div class="card">
            ${title ? `<div class="card-header"><h3>${escapeHtml(title)}</h3></div>` : ''}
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
            <div class="stat-label">${escapeHtml(label)}</div>
            <div class="stat-value">${value}</div>
        </div>
    `;
}

// Create course card HTML
function createCourseCard(course) {
    return `
        <div class="course-card" data-course-id="${course.id}">
            <div class="course-header">
                <div class="course-title">${escapeHtml(course.name)}</div>
                <div class="course-code">${escapeHtml(course.code)}</div>
            </div>
            <div class="course-body">
                <div class="course-info">
                    <strong>Level:</strong> ${escapeHtml(course.level)}
                </div>
                <div class="course-info">
                    <strong>Fee:</strong> ${formatCurrency(course.annual_fee)}
                </div>
                <button class="btn btn-primary btn-sm" onclick="viewCourseDetail('${course.id}')">
                    View Details
                </button>
            </div>
        </div>
    `;
}

// Create book card HTML
function createBookCard(book) {
    return `
        <div class="book-card" data-book-id="${book.id}">
            <div class="book-cover">
                📖
            </div>
            <div class="book-body">
                <div class="book-title">${escapeHtml(book.title)}</div>
                <div class="book-info">
                    <strong>Author:</strong> ${escapeHtml(book.author)}
                </div>
                <div class="book-info">
                    <strong>Available:</strong> ${book.available_copies}
                </div>
                <button class="btn btn-primary btn-sm" onclick="issueBook('${book.id}')">
                    Issue Book
                </button>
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
    return `${parseFloat(value).toFixed(1)}%`;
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

// Create table HTML
function createTable(headers, rows) {
    let html = '<table class="table"><thead><tr>';

    headers.forEach(h => {
        html += `<th>${escapeHtml(h)}</th>`;
    });

    html += '</tr></thead><tbody>';

    rows.forEach(row => {
        html += '<tr>';
        row.forEach(cell => {
            html += `<td>${cell !== null && cell !== void 0 ? cell : ''}</td>`;
        });
        html += '</tr>';
    });

    html += '</tbody></table>';
    return html;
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

// Toggle sidebar on mobile
function toggleSidebar() {
    const sidebar = document.querySelector('.sidebar');
    sidebar?.classList.toggle('active');
}

// Hide sidebar on navigation
function hideSidebarOnNavigate() {
    const sidebar = document.querySelector('.sidebar');
    if (window.innerWidth < 1024) {
        sidebar?.classList.remove('active');
    }
}
