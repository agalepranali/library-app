// ============================================
// MAIN APP INITIALIZATION
// ============================================

document.addEventListener('DOMContentLoaded', async function () {
    log('App initialized');

    // Initialize page navigation
    initializeNavigation();

    // Initialize theme toggle
    initializeThemeToggle();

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

function applyTheme(page) {
    const themes = {
        dashboard: { h: 221, s: '83%', l: '53%', bg: '#f8fafc', bgRgb: '248, 250, 252', darkBg: '#0f172a', darkBgRgb: '15, 23, 42' },
        users: { h: 142, s: '71%', l: '45%', bg: '#f0fdf4', bgRgb: '240, 253, 244', darkBg: '#052e16', darkBgRgb: '5, 46, 22' },
        courses: { h: 199, s: '89%', l: '48%', bg: '#f0f9ff', bgRgb: '240, 249, 255', darkBg: '#082f49', darkBgRgb: '8, 47, 73' },
        admissions: { h: 282, s: '44%', l: '47%', bg: '#faf5ff', bgRgb: '250, 245, 255', darkBg: '#3b0764', darkBgRgb: '59, 7, 100' },
        payments: { h: 160, s: '84%', l: '39%', bg: '#ecfdf5', bgRgb: '236, 253, 245', darkBg: '#064e3b', darkBgRgb: '6, 78, 59' },
        attendance: { h: 338, s: '71%', l: '53%', bg: '#fdf2f8', bgRgb: '253, 242, 248', darkBg: '#500724', darkBgRgb: '80, 7, 36' },
        results: { h: 45, s: '93%', l: '47%', bg: '#fefce8', bgRgb: '254, 252, 232', darkBg: '#422006', darkBgRgb: '66, 32, 6' },
        library: { h: 32, s: '95%', l: '54%', bg: '#fff7ed', bgRgb: '255, 247, 237', darkBg: '#431407', darkBgRgb: '67, 20, 7' },
        academic: { h: 12, s: '76%', l: '61%', bg: '#fff1f2', bgRgb: '255, 241, 242', darkBg: '#4c0519', darkBgRgb: '76, 5, 25' },
        gallery: { h: 262, s: '83%', l: '58%', bg: '#f5f3ff', bgRgb: '245, 243, 255', darkBg: '#2e1065', darkBgRgb: '46, 16, 101' },
    };

    const theme = themes[page] || themes['dashboard'];
    
    let styleEl = document.getElementById('dynamic-theme');
    if (!styleEl) {
        styleEl = document.createElement('style');
        styleEl.id = 'dynamic-theme';
        document.head.appendChild(styleEl);
    }
    
    styleEl.textContent = `
        :root {
            --primary-h: ${theme.h};
            --primary-s: ${theme.s};
            --primary-l: ${theme.l};
            --bg-main: ${theme.bg};
            --bg-main-rgb: ${theme.bgRgb};
        }
        :root[data-theme="dark"] {
            --bg-main: ${theme.darkBg};
            --bg-main-rgb: ${theme.darkBgRgb};
        }
    `;
}

// ============================================
// THEME INITIALIZATION
// ============================================

function initializeThemeToggle() {
    const toggleBtn = document.getElementById('themeToggleBtn');
    
    // Set initial theme
    const savedTheme = localStorage.getItem('theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const currentTheme = savedTheme || (prefersDark ? 'dark' : 'light');
    
    document.documentElement.setAttribute('data-theme', currentTheme);
    
    if (toggleBtn) {
        updateThemeIcon(toggleBtn, currentTheme);
        
        toggleBtn.addEventListener('click', () => {
            const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
            const newTheme = isDark ? 'light' : 'dark';
            
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(toggleBtn, newTheme);
        });
    }
}

function updateThemeIcon(btn, theme) {
    if (theme === 'dark') {
        btn.innerHTML = '☀️';
        btn.setAttribute('aria-label', 'Switch to Light Mode');
    } else {
        btn.innerHTML = '🌙';
        btn.setAttribute('aria-label', 'Switch to Dark Mode');
    }
}

async function navigateToPage(page) {
    log('Navigating to page:', page);

    // Apply dynamic theme based on route
    applyTheme(page);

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
