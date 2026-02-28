// ============================================
// AUTHENTICATION MODULE
// ============================================

class AuthManager {
    constructor() {
        this.currentUser = null;
        this.isAuthenticated = false;
        this.init();
    }

    init() {
        // Check if user is already logged in
        const token = localStorage.getItem(CONFIG.TOKEN_KEY);
        const user = localStorage.getItem(CONFIG.USER_KEY);

        if (token && user) {
            this.currentUser = JSON.parse(user);
            this.isAuthenticated = true;
            log('User already logged in:', this.currentUser);
        }
    }

    async login(email, password) {
        try {
            // Make API call
            const response = await AuthAPI.login(email, password);

            this.currentUser = response.user;
            this.isAuthenticated = true;

            log('Login successful:', this.currentUser);
            return response;

        } catch (err) {
            error('Login failed:', err.message);
            throw err;
        }
    }

    async logout() {
        try {
            await AuthAPI.logout();
        } catch (err) {
            log('Logout error (token may have expired):', err.message);
        } finally {
            this.currentUser = null;
            this.isAuthenticated = false;
            this.showLoginPage();
        }
    }

    getCurrentUser() {
        return this.currentUser;
    }

    getUserRole() {
        return this.currentUser?.role || 'guest';
    }

    hasRole(role) {
        return this.currentUser?.role === role;
    }

    hasPermission(permission) {
        // Add permission checking logic here
        return true;
    }

    showLoginPage() {
        document.getElementById('loginPage').classList.add('active');
        document.getElementById('mainPage').classList.remove('active');
    }

    showMainPage() {
        document.getElementById('loginPage').classList.remove('active');
        document.getElementById('mainPage').classList.add('active');
    }
}

// Create global auth instance
const Auth = new AuthManager();

// ============================================
// LOGIN FORM HANDLER
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');

    if (loginForm) {
        loginForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            const rememberMe = document.getElementById('rememberMe').checked;

            try {
                // Show loading
                API.showLoading();

                // Login
                const response = await Auth.login(email, password);

                // Show success message
                showToast(`Welcome back, ${response.user.first_name || 'User'}!`, 'success');

                // Wait a moment then navigate
                setTimeout(() => {
                    Auth.showMainPage();
                    initializeDashboard();
                    updateNavigation();
                }, 1000);

            } catch (err) {
                // Show error message
                const errorMsg = err.message || 'Login failed. Please try again.';
                document.getElementById('loginError').textContent = errorMsg;
                document.getElementById('loginError').style.display = 'block';
                showToast(errorMsg, 'error');
            } finally {
                API.hideLoading();
            }
        });
    }

    // Check if already logged in
    if (Auth.isAuthenticated) {
        Auth.showMainPage();
        initializeDashboard();
        updateNavigation();
    } else {
        Auth.showLoginPage();
    }
});

// ============================================
// LOGOUT HANDLER
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    const logoutBtn = document.getElementById('logoutBtn');

    if (logoutBtn) {
        logoutBtn.addEventListener('click', async function() {
            if (confirm('Are you sure you want to logout?')) {
                await Auth.logout();
            }
        });
    }
});

// ============================================
// UPDATE NAVIGATION
// ============================================

function updateNavigation() {
    const user = Auth.getCurrentUser();

    if (!user) return;

    // Update user info in navbar
    document.getElementById('userDisplayName').textContent = 
        user.first_name + ' ' + user.last_name || user.username;
    document.getElementById('userRole').textContent = 
        user.role.toUpperCase();

    // Update menu based on role
    const role = user.role;
    const menuItems = CONFIG.ROLE_MENUS[role] || [];

    // Hide/show menu items based on role
    document.querySelectorAll('[data-page]').forEach(link => {
        const page = link.getAttribute('data-page');
        if (menuItems.includes(page)) {
            link.parentElement?.classList.remove('hidden');
        } else {
            link.parentElement?.classList.add('hidden');
        }
    });

    log(`Navigation updated for role: ${role}`);
}

// ============================================
// PAGE NAVIGATION HANDLER
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    // Navigation links
    document.querySelectorAll('[data-page]').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();

            const page = this.getAttribute('data-page');
            navigateToPage(page);

            // Update active link
            document.querySelectorAll('[data-page]').forEach(l => 
                l.classList.remove('active')
            );
            this.classList.add('active');
        });
    });
});

function navigateToPage(page) {
    // Hide all content pages
    document.querySelectorAll('.content-page').forEach(p => 
        p.classList.remove('active')
    );

    // Show selected page
    const pageElement = document.getElementById(page + 'Page');
    if (pageElement) {
        pageElement.classList.add('active');

        // Call page initialization function
        const initFunction = window[`init${capitalize(page)}`];
        if (typeof initFunction === 'function') {
            initFunction();
        }
    }

    // Scroll to top
    window.scrollTo(0, 0);
}

function capitalize(str) {
    return str.split('_').map(word => {
        return word.charAt(0).toUpperCase() + word.slice(1);
    }).join('');
}

// Navigate to dashboard on load
function initializeDashboard() {
    navigateToPage('dashboard');
}
