// ============================================
// MAIN APP INITIALIZATION
// ============================================

// ============================================
// THEME MANAGEMENT
// ============================================

function applyTheme(isDark) {
    document.body.classList.toggle('dark', isDark);
    const toggle = document.getElementById('themeToggle');
    if (toggle) toggle.checked = isDark;
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
}

function toggleTheme(isDark) {
    applyTheme(isDark);
}

document.addEventListener('DOMContentLoaded', async function () {
    log('App initialized');

    // Sync toggle checkbox with theme already applied by config.js
    const toggle = document.getElementById('themeToggle');
    if (toggle) toggle.checked = document.body.classList.contains('dark');

    // Initialize page navigation
    initializeNavigation();

    // Check authentication
    if (Auth.isAuthenticated) {
        Auth.showMainPage();
        updateNavigation();
        setTimeout(async () => {
            const currentPage = localStorage.getItem('last_page') || 'dashboard';
            await navigateToPage(currentPage);
        }, 1000);
    } else {
        Auth.showLoginPage();
    }
});

// ============================================
// NAVIGATION INITIALIZATION
// ============================================

function initializeNavigation() {
    // Bind navigation links
    document.querySelectorAll('[data-page]').forEach(link => {
        link.addEventListener('click', async function (e) {
            e.preventDefault();

            const page = this.getAttribute('data-page');
            await navigateToPage(page);

            // Update active state
            document.querySelectorAll('[data-page]').forEach(l =>
                l.classList.remove('active')
            );
            this.classList.add('active');

            // Hide sidebar on mobile
            hideSidebarOnNavigate();
        });
    });

    // Mobile menu toggle
    const menuToggle = document.querySelector('.mobile-menu-toggle');
    if (menuToggle) {
        menuToggle.addEventListener('click', toggleSidebar);
    }
}

// ============================================
// PAGE NAVIGATION
// ============================================

async function navigateToPage(page) {
    log('Navigating to page:', page);

    // Hide all pages
    document.querySelectorAll('.content-page').forEach(p =>
        p.classList.remove('active')
    );

    // Show selected page
    const pageElement = document.getElementById(page + 'Page');
    if (pageElement) {
        pageElement.classList.add('active');

        // Update menu active states
        document.querySelectorAll('[data-page]').forEach(link => {
            if (link.getAttribute('data-page') === page) {
                link.classList.add('active');
                // Also highlight parent if it's a sidebar sub-item pattern (optional)
            } else {
                link.classList.remove('active');
            }
        });

        // Call init function
        const initFunction = window['init' + capitalize(page)];
        if (typeof initFunction === 'function') {
            const result = initFunction();
            // Await if the init function returns a Promise
            if (result && typeof result.then === 'function') {
                await result;
            }
        }

        // Update breadcrumb
        updateBreadcrumb(page);

        // Save last page
        localStorage.setItem('last_page', page);
    }

    window.scrollTo(0, 0);
}

function updateBreadcrumb(page) {
    const breadcrumb = document.getElementById('breadcrumb');
    if (!breadcrumb) return;

    const pageTitle = capitalize(page).replace(/([A-Z])/g, ' $1').trim();

    let html = `
        <li class="breadcrumb-item"><a href="#" onclick="navigateToPage('dashboard')">Home</a></li>
    `;

    if (page !== 'dashboard') {
        html += `<li class="breadcrumb-item active">${pageTitle}</li>`;
    }

    breadcrumb.innerHTML = html;
}

function capitalize(str) {
    return str.split('_').map(word =>
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join('');
}

// ============================================
// HANDLE ERRORS GLOBALLY
// ============================================

window.addEventListener('error', function (event) {
    const errorMsg = event.error ? event.error.message : event.message || 'Unknown error';
    error('Global error:', errorMsg);
    showToast(`Unexpected error: ${errorMsg}`, 'error');
});

window.addEventListener('unhandledrejection', function (event) {
    const reason = event.reason ? (event.reason.message || event.reason) : 'Unknown reason';
    error('Unhandled promise rejection:', reason);
    showToast(`Promise error: ${reason}`, 'error');
});

// ============================================
// SYNC AUTH STATE ACROSS TABS
// ============================================

window.addEventListener('storage', function (event) {
    if (event.key === CONFIG.TOKEN_KEY) {
        if (!event.newValue) {
            // Token was cleared in another tab
            Auth.logout();
        }
    }
});

// ============================================
// PAGE VISIBILITY NOTIFICATION
// ============================================

document.addEventListener('visibilitychange', function () {
    if (document.hidden) {
        log('Application minimized');
    } else {
        log('Application restored');
    }
});

// ============================================
// BEFORE UNLOAD WARNING
// ============================================

window.addEventListener('beforeunload', function (event) {
    // Optional: warn user if there are unsaved changes
    // event.preventDefault();
    // event.returnValue = '';
});

// ============================================
// KEYBOARD SHORTCUTS
// ============================================

document.addEventListener('keydown', function (event) {
    // Escape key - clear search
    if (event.key === 'Escape') {
        const searchInput = document.getElementById('bookSearch');
        if (searchInput) searchInput.value = '';
    }

    // Ctrl+K - Focus search
    if ((event.ctrlKey || event.metaKey) && event.key === 'k') {
        event.preventDefault();
        const searchInput = document.getElementById('bookSearch');
        if (searchInput) searchInput.focus();
    }

    // Ctrl+L - Logout
    if ((event.ctrlKey || event.metaKey) && event.key === 'l') {
        event.preventDefault();
        if (confirm('Logout?')) Auth.logout();
    }
});

// ============================================
// SERVICE WORKER REGISTRATION (for PWA)
// ============================================

if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('service-worker.js').catch(err => {
        log('Service Worker registration failed:', err);
    });
}

// ============================================
// RESPONSIVE SIDEBAR HANDLING
// ============================================

let lastWidth = window.innerWidth;

window.addEventListener('resize', debounce(function () {
    const currentWidth = window.innerWidth;

    // On resize from mobile to desktop or vice versa
    if ((lastWidth < 1024 && currentWidth >= 1024) ||
        (lastWidth >= 1024 && currentWidth < 1024)) {
        const sidebar = document.querySelector('.sidebar');
        if (sidebar) {
            sidebar.classList.remove('active');
        }
    }

    lastWidth = currentWidth;
}, 200));

// ============================================
// API CONFIGURATION VALIDATION
// ============================================

if (!CONFIG.API_BASE_URL) {
    error('API_BASE_URL not configured!');
    showToast('Application configuration error. Please check console.', 'error');
}

log('API Base URL:', CONFIG.API_BASE_URL);

// ============================================
// DEBUG INFO
// ============================================

window.getDebugInfo = function () {
    return {
        user: Auth.getCurrentUser(),
        isAuthenticated: Auth.isAuthenticated,
        apiBaseUrl: CONFIG.API_BASE_URL,
        userAgent: navigator.userAgent,
        timestamp: new Date().toISOString(),
    };
};

log('Debug info available at window.getDebugInfo()');

// ============================================
// EXPORT FOR TESTING
// ============================================

window.AppAPI = {
    auth: AuthAPI,
    student: StudentAPI,
    teacher: TeacherAPI,
    library: LibraryAPI,
    payment: PaymentAPI,
    admin: AdminAPI,
    quiz: QuizAPI,
    academic: AcademicAPI,
    gallery: GalleryAPI,
};

log('App fully initialized');
