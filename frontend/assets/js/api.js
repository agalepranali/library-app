// ============================================
// API SERVICE - Handles all HTTP requests
// ============================================

class APIService {
    constructor() {
        this.baseURL = CONFIG.API_BASE_URL;
        this.timeout = CONFIG.HTTP_TIMEOUT;
    }

    // Get authorization headers
    getHeaders() {
        const token = localStorage.getItem(CONFIG.TOKEN_KEY);
        return {
            'Content-Type': 'application/json',
            'Authorization': token ? `Bearer ${token}` : '',
        };
    }

    // Show loading spinner
    showLoading() {
        document.getElementById('loadingSpinner')?.classList.add('active');
    }

    // Hide loading spinner
    hideLoading() {
        document.getElementById('loadingSpinner')?.classList.remove('active');
    }

    // Make HTTP request
    async request(method, endpoint, data = null, showLoader = true) {
        try {
            if (showLoader) this.showLoading();

            const options = {
                method: method,
                headers: this.getHeaders(),
                timeout: this.timeout,
            };

            if (data && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
                options.body = JSON.stringify(data);
            }

            const response = await fetch(this.baseURL + endpoint, options);

            // Handle 401 - Unauthorized (token expired)
            if (response.status === 401) {
                this.handleUnauthorized();
                throw new Error('Session expired. Please login again.');
            }

            // Parse response
            let responseData = null;
            const contentType = response.headers.get('content-type');

            if (contentType && contentType.includes('application/json')) {
                responseData = await response.json();
            } else {
                responseData = await response.text();
            }

            // Handle error responses
            if (!response.ok) {
                const errorMessage = responseData?.detail || responseData?.message ||
                    responseData?.error || `Error: ${response.status}`;
                error(`API Error [${method} ${endpoint}]:`, errorMessage);
                throw new Error(errorMessage);
            }

            log(`API Success [${method} ${endpoint}]`, responseData);
            return responseData;

        } catch (err) {
            error(`Request failed [${method} ${endpoint}]:`, err);
            throw err;
        } finally {
            if (showLoader) this.hideLoading();
        }
    }

    // GET request
    async get(endpoint, showLoader = true) {
        return this.request('GET', endpoint, null, showLoader);
    }

    // POST request
    async post(endpoint, data, showLoader = true) {
        return this.request('POST', endpoint, data, showLoader);
    }

    // PUT request
    async put(endpoint, data, showLoader = true) {
        return this.request('PUT', endpoint, data, showLoader);
    }

    // PATCH request
    async patch(endpoint, data, showLoader = true) {
        return this.request('PATCH', endpoint, data, showLoader);
    }

    // DELETE request
    async delete(endpoint, showLoader = true) {
        return this.request('DELETE', endpoint, null, showLoader);
    }

    // Handle unauthorized access
    handleUnauthorized() {
        localStorage.removeItem(CONFIG.TOKEN_KEY);
        localStorage.removeItem(CONFIG.USER_KEY);
        window.location.href = '/';
    }

    // Upload file
    async uploadFile(endpoint, input, additionalData = {}) {
        try {
            this.showLoading();

            const formData = new FormData();

            // Handle different types of inputs (ID, element, or file)
            let file;
            if (typeof input === 'string') {
                const el = document.getElementById(input);
                file = el?.files?.[0];
            } else if (input instanceof HTMLInputElement) {
                file = input.files?.[0];
            } else if (input instanceof File) {
                file = input;
            }

            if (!file) throw new Error('No file selected');

            // The backend expects 'image' for gallery, but generic 'file' for others.
            // Let's use 'image' if it's a gallery endpoint or just allow overriding.
            const fileKey = endpoint.includes('gallery') ? 'image' : 'file';
            formData.append(fileKey, file);

            // Add additional data
            for (const [key, value] of Object.entries(additionalData)) {
                if (value !== undefined && value !== null) {
                    formData.append(key, value);
                }
            }

            const token = localStorage.getItem(CONFIG.TOKEN_KEY);
            const headers = {
                'Authorization': token ? `Bearer ${token}` : '',
            };

            const response = await fetch(this.baseURL + endpoint, {
                method: 'POST',
                headers: headers,
                body: formData,
                timeout: this.timeout,
            });

            if (response.status === 401) {
                this.handleUnauthorized();
                throw new Error('Session expired.');
            }

            const responseData = await response.json();

            if (!response.ok) {
                throw new Error(responseData?.detail || 'Upload failed');
            }

            return responseData;

        } catch (err) {
            error('File upload failed:', err);
            throw err;
        } finally {
            this.hideLoading();
        }
    }
}

// Create global API instance
const API = new APIService();

// ============================================
// AUTH API METHODS
// ============================================

const AuthAPI = {
    async login(identifier, password) {
        try {
            const response = await API.post('/auth/login/', {
                username: identifier,  // Django uses 'username' field to represent both
                password: password,
            });

            if (response.token) {
                localStorage.setItem(CONFIG.TOKEN_KEY, response.token);
                localStorage.setItem(CONFIG.USER_KEY, JSON.stringify(response.user));
            }

            return response;
        } catch (err) {
            error('Login failed:', err);
            throw err;
        }
    },

    async logout() {
        try {
            const response = await API.post('/auth/logout/', {});
            log('Logout API call successful', response);
            return response;
        } catch (err) {
            // Log the error but don't throw - allow logout to continue
            log('Logout API error (continuing with local logout):', err.message);
            return { success: false, message: err.message };
        }
    },

    async getProfile() {
        return API.get('/users/profile/', false);
    },

    async updateProfile(data) {
        return API.patch('/users/profile/', data);
    },
};

// ============================================
// STUDENT API METHODS
// ============================================

const StudentAPI = {
    async getAdmissions() {
        return API.get('/admission/');
    },

    async getAdmission() {
        return API.get('/admission/', false);
    },

    async applyAdmission(data) {
        return API.post('/admission/', data);
    },

    async getAttendance() {
        return API.get('/attendance/student/');
    },

    async getResults() {
        return API.get('/results/student/');
    },

    async getCourses() {
        return API.get('/courses/');
    },

    async getSubjects(courseId) {
        return API.get(`/courses/${courseId}/subjects/`);
    },
};

// ============================================
// TEACHER API METHODS
// ============================================

const TeacherAPI = {
    async getCourses() {
        return API.get('/courses/');
    },

    async getStudents() {
        return API.get('/students/');
    },

    async getAttendance() {
        return API.get('/attendance/');
    },

    async markAttendance(data) {
        return API.post('/attendance/', data);
    },

    async getResults() {
        return API.get('/results/');
    },

    async submitResult(data) {
        return API.post('/results/', data);
    },
};

// ============================================
// LIBRARY API METHODS
// ============================================

const LibraryAPI = {
    async searchBooks(query) {
        return API.get(`/library/books/?search=${encodeURIComponent(query)}`, true);
    },

    async getBooks(page = 1) {
        return API.get(`/library/books/?page=${page}`);
    },

    async getBookDetail(bookId) {
        return API.get(`/library/books/${bookId}/`, false);
    },

    async issueBook(bookId) {
        return API.post(`/library/books/${bookId}/issue/`, {});
    },

    async returnBook(bookId) {
        return API.post(`/library/books/${bookId}/return/`, {});
    },

    async getMyBooks() {
        return API.get('/library/my-books/');
    },

    async createBook(data) {
        return API.post('/library/books/', data);
    },

    async updateBook(bookId, data) {
        return API.patch(`/library/books/${bookId}/`, data);
    },

    async deleteBook(bookId) {
        return API.delete(`/library/books/${bookId}/`);
    },
};

// ============================================
// PAYMENT API METHODS
// ============================================

const PaymentAPI = {
    async getPayments() {
        return API.get('/payments/');
    },

    async getPaymentDetail(paymentId) {
        return API.get(`/payments/${paymentId}/`, false);
    },

    async initiatePayment(data) {
        return API.post('/payments/initiate/', data);
    },

    async verifyPayment(data) {
        return API.post('/payments/verify/', data);
    },

    async updatePayment(paymentId, data) {
        return API.patch(`/payments/${paymentId}/update/`, data);
    },
};

// ============================================
// ADMIN API METHODS
// ============================================

const AdminAPI = {
    async getStudents() {
        return API.get('/students/');
    },

    async getAdmissions() {
        return API.get('/admission/');
    },

    async approveAdmission(admissionId) {
        return API.patch(`/admission/${admissionId}/`, { status: 'approved' });
    },

    async rejectAdmission(admissionId, reason) {
        return API.patch(`/admission/${admissionId}/`, {
            status: 'rejected',
            rejection_reason: reason
        });
    },

    async deleteAdmission(admissionId) {
        return API.delete(`/admission/${admissionId}/`);
    },

    async getPayments() {
        return API.get('/payments/');
    },

    async getUsers() {
        return API.get('/users/');
    },

    async createUser(data) {
        return API.post('/users/', data);
    },

    async updateUser(userId, data) {
        return API.patch(`/users/${userId}/`, data);
    },

    async deleteUser(userId) {
        return API.delete(`/users/${userId}/`);
    },

    async createCourse(data) {
        return API.post('/courses/', data);
    },

    async updateCourse(courseId, data) {
        return API.patch(`/courses/${courseId}/`, data);
    },

    async deleteCourse(courseId) {
        return API.delete(`/courses/${courseId}/`);
    },
};

// ============================================
// ACADEMIC EXTRAS API
// ============================================

const AcademicAPI = {
    async getSyllabi() {
        return API.get('/academics/syllabi/');
    },

    async createSyllabus(formData) {
        return API.uploadFile('/academics/syllabi/', formData);
    },

    async updateSyllabus(syllabusId, formData) {
        return API.uploadFile(`/academics/syllabi/${syllabusId}/`, formData, 'PATCH');
    },

    async deleteSyllabus(syllabusId) {
        return API.delete(`/academics/syllabi/${syllabusId}/`);
    },

    async getNotes() {
        return API.get('/academics/notes/');
    },

    async createNote(formData) {
        return API.uploadFile('/academics/notes/', formData);
    },

    async updateNote(noteId, formData) {
        return API.uploadFile(`/academics/notes/${noteId}/`, formData, 'PATCH');
    },

    async deleteNote(noteId) {
        return API.delete(`/academics/notes/${noteId}/`);
    },

    // Alias used by quiz.js and notes.js
    async getCourseSubjects(courseId) {
        return API.get(`/courses/${courseId}/subjects/`, false);
    },
};

const QuizAPI = {
    async getQuizzes() {
        return API.get('/quiz/');
    },

    async getQuizDetail(id) {
        return API.get(`/quiz/${id}/`);
    },

    async createQuiz(data) {
        return API.post('/quiz/', data);
    },

    async updateQuiz(quizId, data) {
        return API.patch(`/quiz/${quizId}/`, data);
    },

    async deleteQuiz(quizId) {
        return API.delete(`/quiz/${quizId}/`);
    },
};

const GalleryAPI = {
    async getGalleries() {
        return API.get('/gallery/');
    },
    async uploadImage(fileInputOrEl, additionalData) {
        return API.uploadFile('/gallery/', fileInputOrEl, additionalData);
    },
    async deleteImage(itemId) {
        return API.delete(`/gallery/${itemId}/`);
    }
};
