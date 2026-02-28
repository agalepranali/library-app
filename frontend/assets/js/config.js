// ============================================
// CONFIGURATION
// ============================================

const CONFIG = {
    // Backend API Base URL - Change this to your Django server URL
    API_BASE_URL: 'http://127.0.0.1:8000/api',
    
    // Token storage key
    TOKEN_KEY: 'auth_token',
    USER_KEY: 'current_user',
    
    // API Endpoints
    ENDPOINTS: {
        // Auth
        LOGIN: '/auth/login/',
        LOGOUT: '/auth/logout/',
        
        // Users
        USER_PROFILE: '/users/profile/',
        USER_UPDATE: '/users/profile/update/',
        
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
    },
    
    // Role-based navigation
    ROLE_MENUS: {
        student: ['dashboard', 'profile', 'courses', 'attendance', 'results', 'library', 'payments'],
        teacher: ['dashboard', 'profile', 'courses', 'students', 'attendance', 'results'],
        parent: ['dashboard', 'profile', 'students', 'attendance', 'results', 'payments'],
        admin: ['dashboard', 'profile', 'students', 'courses', 'teachers', 'admissions', 'payments'],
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
