// ============================================
// CONFIGURATION
// ============================================

const CONFIG = {
    // Backend API Base URL - Change this to your Django server URL
    API_BASE_URL: 'http://127.0.0.1:8000/api',
    MEDIA_BASE_URL: 'http://127.0.0.1:8000', // For media files

    // Token storage key
    TOKEN_KEY: 'auth_token',
    USER_KEY: 'current_user',

    // API Endpoints
    ENDPOINTS: {
        // Auth
        LOGIN: '/auth/login/',
        LOGOUT: '/auth/logout/',

        USER_PROFILE: '/users/profile/',
        USER_UPDATE: '/users/profile/update/',
        USERS: '/users/',
        USER_DETAIL: '/users/{id}/',

        // Courses
        COURSES: '/courses/',
        COURSE_DETAIL: '/courses/{id}/',
        COURSE_SUBJECTS: '/courses/{id}/subjects/',

        // Students
        STUDENTS: '/students/',
        STUDENT_DETAIL: '/students/{id}/',
        STUDENT_ADMISSION: '/students/{id}/admission/',

        // Attendance
        ATTENDANCE: '/attendance/',
        ATTENDANCE_STUDENT: '/attendance/student/',

        // Results
        RESULTS: '/results/',
        RESULTS_STUDENT: '/results/student/',

        // Library
        BOOKS: '/library/books/',
        BOOK_DETAIL: '/library/books/{id}/',
        BOOK_ISSUE: '/library/books/{id}/issue/',
        BOOK_RETURN: '/library/books/{id}/return/',
        MY_BOOKS: '/library/my-books/',

        // Payments
        PAYMENTS: '/payments/',
        PAYMENT_DETAIL: '/payments/{id}/',
        PAYMENT_INITIATE: '/payments/initiate/',
        PAYMENT_VERIFY: '/payments/verify/',

        // Admission
        ADMISSION: '/admission/',
        ADMISSION_DETAIL: '/admission/{id}/',

        // Academic Extras
        SYLLABI: '/academics/syllabi/',
        NOTES: '/academics/notes/',
        QUIZZES: '/quiz/',
        GALLERY: '/gallery/',
    },

    // Role-based navigation
    ROLE_MENUS: {
        student: ['dashboard', 'profile', 'courses', 'attendance', 'results', 'library', 'payments', 'syllabi', 'notes', 'quiz', 'gallery'],
        teacher: ['dashboard', 'profile', 'courses', 'attendance', 'results', 'syllabi', 'notes', 'quiz', 'gallery', 'admissions'],
        parent: ['dashboard', 'profile', 'attendance', 'results', 'payments', 'gallery'],
        admin: ['dashboard', 'users', 'profile', 'courses', 'attendance', 'results', 'syllabi', 'notes', 'admissions', 'payments', 'library', 'quiz', 'gallery'],
        accountant: ['dashboard', 'profile', 'payments', 'admissions', 'gallery'],
        librarian: ['dashboard', 'profile', 'library', 'gallery'],
    },

    // HTTP Timeout (ms)
    HTTP_TIMEOUT: 30000,

    // Pagination
    ITEMS_PER_PAGE: 10,
};

// Utility function to get endpoint URL
function getEndpoint(endpointName, params = {}) {
    let endpoint = CONFIG.ENDPOINTS[endpointName];

    if (!endpoint) {
        console.error(`Endpoint '${endpointName}' not found in config`);
        return null;
    }

    // Replace dynamic parameters
    for (const [key, value] of Object.entries(params)) {
        endpoint = endpoint.replace(`{${key}}`, value);
    }

    return CONFIG.API_BASE_URL + endpoint;
}

// Utility function to get full URL
function getFullUrl(endpoint) {
    return CONFIG.API_BASE_URL + endpoint;
}

// Utility function to format image URL for media files
function formatImageUrl(url) {
    if (!url) return 'assets/img/placeholder.png';
    if (url.startsWith('http')) return url;
    return CONFIG.MEDIA_BASE_URL + url;
}

// Apply saved theme immediately to prevent flash of wrong theme
(function () {
    const saved = localStorage.getItem('theme');
    const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    if (saved === 'dark' || (!saved && prefersDark)) {
        document.body.classList.add('dark');
    }
})();

// Debug mode (set to true for development)
const DEBUG = true;

function log(...args) {
    if (DEBUG) {
        console.log('[Abhyas Academy]', ...args);
    }
}

function error(...args) {
    if (DEBUG) {
        console.error('[Abhyas Academy ERROR]', ...args);
    }
}
