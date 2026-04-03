// ============================================
// DASHBOARD MODULE
// ============================================

async function initDashboard() {
    const user = Auth.getCurrentUser();
    const role = user?.role;

    log('Loading dashboard for role:', role);

    // Clear previous content
    const dashboardContent = document.getElementById('dashboardContent');
    dashboardContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        if (role === 'student') {
            await loadStudentDashboard();
        } else if (role === 'teacher') {
            await loadTeacherDashboard();
        } else if (role === 'parent') {
            await loadParentDashboard();
        } else if (role === 'admin') {
            await loadAdminDashboard();
        }
    } catch (err) {
        error('Dashboard loading failed:', err);
        dashboardContent.innerHTML = createEmptyState(
            '⚠️',
            'Dashboard Error',
            'Failed to load dashboard. Please try again.'
        );
    }
}

// ============================================
// STUDENT DASHBOARD
// ============================================

async function loadStudentDashboard() {
    const user = Auth.getCurrentUser();
    const dashboardContent = document.getElementById('dashboardContent');
    const subtitle = document.getElementById('dashboardSubtitle');

    // avoid showing 'NA' as a name
    const nick = user.first_name && !/^NA$/i.test(user.first_name) ? user.first_name : '';
    subtitle.textContent = `Welcome back${nick ? ', ' + nick : ''}!`;

    try {
        // Fetch data
        const [admission, courses, attendanceResp, results] = await Promise.all([
            StudentAPI.getAdmission().catch(() => null),
            StudentAPI.getCourses().catch(() => []),
            StudentAPI.getAttendance().catch(() => null),
            StudentAPI.getResults().catch(() => []),
        ]);

        // attendanceResp may be null (error), or an object containing summary
        // and records.  Normalize it so that `attendance` always refers to the
        // summary object and `attendance.records` holds the list.
        let attendance = null;
        if (attendanceResp) {
            if (Array.isArray(attendanceResp)) {
                // old-style response, treat as records only
                const total = attendanceResp.length;
                const present = attendanceResp.filter(a => a.status === 'present').length;
                const pct = total > 0 ? (present / total * 100).toFixed(1) : 0;
                attendance = { records: attendanceResp, total, present, percentage: pct };
            } else {
                attendance = attendanceResp;
            }
        }

        let html = '';
        // Overview Stats Grid
        html += '<div class="dashboard-grid">';

        if (admission) {
            html += createStatCard('Admission Status',
                getStatusBadge(admission.status || 'pending'),
                'success'
            );
            html += createStatCard('Student ID',
                admission.admission_student_id || 'N/A',
                'primary'
            );
        } else {
            html += createStatCard('Admission Status',
                getStatusBadge('pending'),
                'info'
            );
        }

        html += createStatCard('Enrolled Courses',
            courses.length || 0,
            'primary'
        );

        if (attendance && attendance.percentage !== undefined) {
            const attendancePercent = parseFloat(attendance.percentage);
            const type = attendancePercent >= 75 ? 'success' : 'danger';
            html += createStatCard('Attendance',
                formatPercentage(attendancePercent),
                type
            );
        }

        html += createStatCard('Test Results',
            results.length || 0,
            'info'
        );

        // Library quick link for students with issued books
        if (typeof LibraryAPI !== 'undefined') {
            try {
                const myBooks = await LibraryAPI.getMyBooks().catch(() => []);
                if (myBooks && myBooks.length > 0) {
                    html += createStatCard('Library',
                        `<a href="#" onclick="navigateToPage('library'); return false;" class="text-decoration-none">View Issued</a>`,
                        'primary'
                    );
                }
            } catch (err) {
                console.warn('LibraryAPI not available:', err);
            }
        }

        html += '</div>';

        // Recent Results Section
        if (results && results.length > 0) {
            html += '<h3 class="section-title mt-4 mb-3">Recent Test Results</h3>';
            html += createCard(
                null,
                createTable(
                    ['Subject', 'Marks', 'Grade', 'Date'],
                    results.slice(0, 5).map(r => [
                        escapeHtml(r.subject),
                        `${r.obtained_marks}/${r.total_marks}`,
                        `<span style="color: ${getGradeColor(r.grade)}; font-weight: bold;">${r.grade}</span>`,
                        formatDate(r.test_date)
                    ])
                )
            );
        }

        // My Courses Section
        if (courses && courses.length > 0) {
            html += '<h3 class="section-title mt-4 mb-3">My Courses</h3>';
            html += '<div class="dashboard-grid">';
            courses.slice(0, 6).forEach(course => {
                html += createCourseCard(course);
            });
            html += '</div>';
        }

        dashboardContent.innerHTML = html;

    } catch (err) {
        error('Student dashboard error:', err);
        dashboardContent.innerHTML = createEmptyState(
            '⚠️',
            'Error Loading Dashboard',
            err.message
        );
    }
}

// ============================================
// TEACHER DASHBOARD
// ============================================

async function loadTeacherDashboard() {
    const user = Auth.getCurrentUser();
    const dashboardContent = document.getElementById('dashboardContent');
    const subtitle = document.getElementById('dashboardSubtitle');

    subtitle.textContent = `Welcome, Prof. ${user.last_name}!`;

    try {
        const [courses, students] = await Promise.all([
            TeacherAPI.getCourses().catch(() => []),
            TeacherAPI.getStudents().catch(() => []),
        ]);

        let html = '<div class="dashboard-grid">';

        html += createStatCard('Total Courses', courses.length || 0, 'primary');
        html += createStatCard('Total Students', students.length || 0, 'success');
        html += createStatCard('Active Classes', Math.min(courses.length, students.length) || 0, 'info');
        html += createStatCard('Resources', 'Ready', 'success');

        html += '</div>';

        // Quick Actions
        html += '<h3 class="section-title mt-4 mb-3">Quick Actions</h3>';
        html += createCard(
            null,
            `
            <div class="admin-links-grid">
                <button class="admin-link-card" onclick="navigateToPage('attendance'); return false;">
                    <span class="icon">📋</span>
                    <span>Mark Attendance</span>
                </button>
                <button class="admin-link-card" onclick="navigateToPage('results'); return false;">
                    <span class="icon">📊</span>
                    <span>Submit Results</span>
                </button>
                <button class="admin-link-card" onclick="navigateToPage('courses'); return false;">
                    <span class="icon">📚</span>
                    <span>Manage Courses</span>
                </button>
                <button class="admin-link-card" onclick="navigateToPage('notes'); return false;">
                    <span class="icon">📝</span>
                    <span>Upload Notes</span>
                </button>
            </div>
            `
        );

        dashboardContent.innerHTML = html;

    } catch (err) {
        error('Teacher dashboard error:', err);
        dashboardContent.innerHTML = createEmptyState('⚠️', 'Error Loading Dashboard', err.message);
    }
}

// ============================================
// PARENT DASHBOARD
// ============================================

async function loadParentDashboard() {
    const user = Auth.getCurrentUser();
    const dashboardContent = document.getElementById('dashboardContent');
    const subtitle = document.getElementById('dashboardSubtitle');

    subtitle.textContent = `Welcome, ${user.first_name}!`;

    try {
        // Fetch data
        const [attendance, results] = await Promise.all([
            StudentAPI.getAttendance().catch(() => null),
            StudentAPI.getResults().catch(() => []),
        ]);

        let html = '<div class="dashboard-grid">';

        html += createStatCard('Children Enrolled', 1, 'primary');

        if (attendance && attendance.percentage) {
            const attendancePercent = parseFloat(attendance.percentage);
            const type = attendancePercent >= 75 ? 'success' : 'danger';
            html += createStatCard('Average Attendance', formatPercentage(attendancePercent), type);
        } else {
            html += createStatCard('Average Attendance', 'N/A', 'info');
        }

        html += createStatCard('Pending Fees', '₹ 0', 'success');
        html += createStatCard('Recent Grade', results.length > 0 ? results[0].grade : 'N/A', 'primary');

        html += '</div>';

        // Child's Performance
        if (results && results.length > 0) {
            html += '<h3 class="section-title mt-4 mb-3">Child\'s Academic Performance</h3>';
            html += createCard(
                null,
                createTable(
                    ['Subject', 'Marks', 'Grade', 'Date'],
                    results.slice(0, 5).map(r => [
                        escapeHtml(r.subject),
                        `${r.obtained_marks}/${r.total_marks}`,
                        `<span style="color: ${getGradeColor(r.grade)}; font-weight: bold;">${r.grade}</span>`,
                        formatDate(r.test_date)
                    ])
                )
            );
        }

        // Quick Actions
        html += '<h3 class="section-title mt-4 mb-3">Quick Access</h3>';
        html += createCard(
            null,
            `
            <div class="admin-links-grid">
                <button class="admin-link-card" onclick="navigateToPage('results'); return false;">
                    <span class="icon">📊</span>
                    <span>View Results</span>
                </button>
                <button class="admin-link-card" onclick="navigateToPage('attendance'); return false;">
                    <span class="icon">📋</span>
                    <span>Check Attendance</span>
                </button>
                <button class="admin-link-card" onclick="navigateToPage('payments'); return false;">
                    <span class="icon">💳</span>
                    <span>Payments</span>
                </button>
                <button class="admin-link-card" onclick="navigateToPage('profile'); return false;">
                    <span class="icon">👤</span>
                    <span>Profile</span>
                </button>
            </div>
            `
        );

        dashboardContent.innerHTML = html;

    } catch (err) {
        error('Parent dashboard error:', err);
        dashboardContent.innerHTML = createEmptyState('⚠️', 'Error Loading Dashboard', err.message);
    }
}

// ============================================
// ADMIN DASHBOARD
// ============================================

async function loadAdminDashboard() {
    const user = Auth.getCurrentUser();
    const dashboardContent = document.getElementById('dashboardContent');
    const subtitle = document.getElementById('dashboardSubtitle');

    subtitle.textContent = `Administrator Panel`;

    try {
        // Fetch real data
        log('Fetching admin stats...');
        const [students, admissions, payments, courses] = await Promise.all([
            AdminAPI.getStudents().then(res => { log('Students fetched:', res.length); return res; }).catch(err => { error('Students fetch failed:', err); return []; }),
            AdminAPI.getAdmissions().then(res => { log('Admissions fetched:', res.length); return res; }).catch(err => { error('Admissions fetch failed:', err); return []; }),
            AdminAPI.getPayments().then(res => { log('Payments fetched:', res.length); return res; }).catch(err => { error('Payments fetch failed:', err); return []; }),
            TeacherAPI.getCourses().then(res => { log('Courses fetched:', res.length); return res; }).catch(err => { error('Courses fetch failed:', err); return []; }),
        ]);

        log('Calculating dashboard totals...');

        const pendingAdmissionsCount = admissions.filter(a => a.status === 'pending').length;
        const pendingPaymentsAmount = payments
            .filter(p => p.status === 'pending')
            .reduce((sum, p) => sum + parseFloat(p.amount || 0), 0);

        let html = '';

        // Key Metrics Grid
        html += '<div class="dashboard-grid">';
        html += createStatCard('Total Students', students.length || 0, 'primary');
        html += createStatCard('Pending Admissions', pendingAdmissionsCount, 'warning');
        html += createStatCard('Pending Payments', formatCurrency(pendingPaymentsAmount), 'danger');
        html += createStatCard('Active Courses', courses.length || 0, 'success');
        html += '</div>';

        // Recent Activity Header
        html += '<h3 class="section-title mt-4 mb-3">Recent Activity</h3>';

        // Recent Admissions & Payments Grid
        html += '<div class="activity-grid">';

        // Recent Admissions
        html += createCard(
            null,
            admissions.length > 0 ? createTable(
                ['Name', 'Course', 'Status', 'Date'],
                admissions.slice(0, 5).map(a => [
                    escapeHtml(formatName(a.first_name || '', a.last_name || '')),
                    escapeHtml(a.course_name || 'N/A'),
                    getStatusBadge(a.status),
                    formatDate(a.created_at || new Date())
                ])
            ) : '<div style="padding: 32px; text-align: center; color: var(--text-muted);">No recent admissions found.</div>'
        );

        // Recent Payments
        html += createCard(
            null,
            payments.length > 0 ? createTable(
                ['Student', 'Amount', 'Status', 'Date'],
                payments.slice(0, 5).map(p => [
                    escapeHtml(p.student || 'Student'),
                    formatCurrency(p.amount),
                    getStatusBadge(p.status),
                    formatDate(p.created_at || new Date())
                ])
            ) : '<div style="padding: 32px; text-align: center; color: var(--text-muted);">No recent payments found.</div>'
        );

        html += '</div>';

        // Admin Functions
        html += '<h3 class="section-title mt-4 mb-3">Quick Navigation</h3>';
        html += createCard(
            null,
            `
            <div class="admin-links-grid">
                <a href="#" class="admin-link-card" onclick="navigateToPage('users'); return false;">
                    <span class="icon">👥</span>
                    <span>Manage Users</span>
                </a>
                <a href="#" class="admin-link-card" onclick="navigateToPage('courses'); return false;">
                    <span class="icon">📚</span>
                    <span>Manage Courses</span>
                </a>
                <a href="#" class="admin-link-card" onclick="navigateToPage('admissions'); return false;">
                    <span class="icon">🎓</span>
                    <span>Process Admissions</span>
                </a>
                <a href="#" class="admin-link-card" onclick="navigateToPage('payments'); return false;">
                    <span class="icon">💳</span>
                    <span>Track Payments</span>
                </a>
                <a href="#" class="admin-link-card" onclick="navigateToPage('attendance'); return false;">
                    <span class="icon">📋</span>
                    <span>Manage Attendance</span>
                </a>
                <a href="#" class="admin-link-card" onclick="navigateToPage('results'); return false;">
                    <span class="icon">📊</span>
                    <span>View Results</span>
                </a>
            </div>
            `
        );

        dashboardContent.innerHTML = html;

    } catch (err) {
        error('Admin dashboard error:', err);
        dashboardContent.innerHTML = createEmptyState('⚠️', 'Error Loading Dashboard', err.message);
    }
}
