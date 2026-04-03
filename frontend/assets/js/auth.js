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

    async login(identifier, password) {
        try {
            // Make API call
            const response = await AuthAPI.login(identifier, password);

            this.currentUser = response.user;
            this.isAuthenticated = true;

            // Save to local storage
            localStorage.setItem(CONFIG.TOKEN_KEY, response.token);
            localStorage.setItem(CONFIG.USER_KEY, JSON.stringify(response.user));

            log('Login successful:', this.currentUser);
            return response;

        } catch (err) {
            error('Login failed:', err.message);
            throw err;
        }
    }

    async logout() {
        try {
            log('Initiating logout...');

            // Call API logout endpoint (but continue even if it fails)
            try {
                await AuthAPI.logout();
                log('Backend logout completed successfully');
            } catch (apiErr) {
                log('Backend logout failed, continuing with local cleanup:', apiErr.message);
            }

            // Clear all storage data
            log('Clearing local storage...');
            localStorage.removeItem(CONFIG.TOKEN_KEY);
            localStorage.removeItem(CONFIG.USER_KEY);
            sessionStorage.clear();

            // Reset auth state
            this.currentUser = null;
            this.isAuthenticated = false;

            log('Logout complete, redirecting to login page...');

            // Ensure redirect happens with a small delay to allow logs to process
            setTimeout(() => {
                window.location.href = '/';
            }, 100);

        } catch (err) {
            // Even if there's an error, try to redirect
            error('Critical logout error:', err);
            localStorage.clear();
            sessionStorage.clear();
            setTimeout(() => {
                window.location.href = '/';
            }, 100);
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
        document.body.classList.add('login-bg');
        document.getElementById('loginPage').classList.add('active');
        document.getElementById('mainPage').classList.remove('active');
    }

    showMainPage() {
        document.body.classList.remove('login-bg');
        document.getElementById('loginPage').classList.remove('active');
        document.getElementById('mainPage').classList.add('active');
    }
}

// Create global auth instance
const Auth = new AuthManager();

// ============================================
// LOGIN FORM HANDLER
// ============================================

document.addEventListener('DOMContentLoaded', function () {
    // 1. Login Form Handler
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async function (e) {
            e.preventDefault();
            const identifier = document.getElementById('loginIdentifier').value;
            const password = document.getElementById('password').value;
            try {
                API.showLoading();
                const response = await Auth.login(identifier, password);
                showToast(`Welcome back, ${response.user.first_name || 'User'}!`, 'success');
                setTimeout(() => {
                    Auth.showMainPage();
                    navigateToPage('dashboard');
                    updateNavigation();
                }, 1000);
            } catch (err) {
                const errorMsg = err.message || 'Login failed. Please try again.';
                document.getElementById('loginError').textContent = errorMsg;
                document.getElementById('loginError').style.display = 'block';
                showToast(errorMsg, 'error');
            } finally {
                API.hideLoading();
            }
        });
    }

    // 2. Logout Button Handler
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        log('Logout button listener attached');
        logoutBtn.onclick = async function (e) {
            e.preventDefault();
            log('Logout button clicked');
            if (confirm('Are you sure you want to logout?')) {
                try {
                    logoutBtn.disabled = true;
                    logoutBtn.textContent = 'Logging out...';
                    await Auth.logout();
                } catch (err) {
                    error('Logout handler error:', err);
                    // Redirect anyway on error
                    setTimeout(() => {
                        window.location.href = '/';
                    }, 500);
                }
            }
        };
    }

    // 3. Initial Auth Check
    if (Auth.isAuthenticated) {
        Auth.showMainPage();
        navigateToPage('dashboard');
        updateNavigation();
    } else {
        Auth.showLoginPage();
    }
});

// ============================================
// UPDATE NAVIGATION
// ============================================

function updateNavigation() {
    try {
        const user = Auth.getCurrentUser();

        if (!user) {
            log('No user found for navigation update');
            return;
        }

        // Update user info in navbar
        const displayNameElem = document.getElementById('userDisplayName');
        const roleElem = document.getElementById('userRole');

        if (displayNameElem) {
            const firstName = user.first_name || '';
            const lastName = user.last_name || '';
            const fullName = (firstName + ' ' + lastName).trim();
            displayNameElem.textContent = fullName || user.username || 'User';
        }

        if (roleElem && user.role) {
            roleElem.textContent = user.role.toUpperCase();

            // Log role for debugging
            log(`Setting body class for role: ${user.role}`);

            // Add role-based class to body for easy styling
            document.body.className = document.body.className
                .split(' ')
                .filter(c => !c.startsWith('role-'))
                .join(' ');
            document.body.classList.add(`role-${user.role}`);
        }

        // Update menu based on role
        const role = user.role;
        const menuItems = CONFIG.ROLE_MENUS[role] || [];

        // First hide ALL nav items, then show only those in this role's menu.
        // This prevents stale visibility from a previous session or role.
        document.querySelectorAll('[data-page]').forEach(link => {
            const page = link.getAttribute('data-page');
            const li = link.parentElement;
            if (!li) return;
            if (menuItems.includes(page)) {
                li.classList.remove('hidden');
                li.style.display = '';   // clear any inline display set by CSS role classes
            } else {
                li.classList.add('hidden');
            }
        });

        log(`Navigation updated for role: ${role}`);
    } catch (err) {
        error('Error in updateNavigation:', err);
    }
}

