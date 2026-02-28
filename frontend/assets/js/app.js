// ============================================
// MAIN APP INITIALIZATION
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    log('App initialized');

    // Initialize page navigation
    initializeNavigation();

    // Check authentication
    if (Auth.isAuthenticated) {
        Auth.showMainPage();
        initializeDashboard();
        updateNavigation();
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
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const page = this.getAttribute('data-page');
            navigateToPage(page);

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

function navigateToPage(page) {
    // Hide all pages
    document.querySelectorAll('.content-page').forEach(p => 
        p.classList.remove('active')
    );

    // Show selected page
    const pageElement = document.getElementById(page + 'Page');
    if (pageElement) {
        pageElement.classList.add('active');

        // Call init function
        const initFunction = window['init' + capitalize(page)];
        if (typeof initFunction === 'function') {
            initFunction();
        }
    }

    window.scrollTo(0, 0);
}

function capitalize(str) {
    return str.split('_').map(word => 
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join('');
}

// ============================================
// HANDLE ERRORS GLOBALLY
// ============================================

window.addEventListener('error', function(event) {
    error('Global error:', event.error);
    showToast('An unexpected error occurred', 'error');
});

window.addEventListener('unhandledrejection', function(event) {
    error('Unhandled promise rejection:', event.reason);
    showToast('An unexpected error occurred', 'error');
});

// ============================================
// SYNC AUTH STATE ACROSS TABS
// ============================================

window.addEventListener('storage', function(event) {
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

document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        log('Application minimized');
    } else {
        log('Application restored');
    }
});

// ============================================
// BEFORE UNLOAD WARNING
// ============================================

window.addEventListener('beforeunload', function(event) {
    // Optional: warn user if there are unsaved changes
    // event.preventDefault();
    // event.returnValue = '';
});

// ============================================
// KEYBOARD SHORTCUTS
// ============================================

document.addEventListener('keydown', function(event) {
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

window.addEventListener('resize', debounce(function() {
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

window.getDebugInfo = function() {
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
};

log('App fully initialized');
