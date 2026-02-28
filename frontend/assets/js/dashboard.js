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

    subtitle.textContent = `Welcome, ${user.first_name}!`;

    try {
        // Fetch data
        const [admission, courses, attendance, results] = await Promise.all([
            StudentAPI.getAdmission().catch(() => null),
            StudentAPI.getCourses().catch(() => []),
            StudentAPI.getAttendance().catch(() => null),
            StudentAPI.getResults().catch(() => []),
        ]);

        let html = '<div class="dashboard-grid">';

        // Admission Status Card
        if (admission) {
            html += createStatCard('Admission Status',
                getStatusBadge(admission.status),
                'success'
            );
            html += createStatCard('Student ID',
                admission.admission_student_id || 'N/A',
                'primary'
            );
        }

        // Enrolled Courses
        html += createStatCard('Enrolled Courses',
            courses.length || 0,
            'primary'
        );

        // Attendance
        if (attendance && attendance.percentage) {
            const attendancePercent = parseFloat(attendance.percentage);
            const type = attendancePercent >= 75 ? 'success' : 'danger';
            html += createStatCard('Attendance',
                formatPercentage(attendancePercent),
                type
            );
        }

        // Results Count
        html += createStatCard('Test Results',
            results.length || 0,
            'primary'
        );

        html += '</div>';

        // Recent Results
        if (results && results.length > 0) {
            html += '<h3>Recent Test Results</h3>';
            html += createTable(
                ['Subject', 'Marks', 'Grade', 'Date'],
                results.slice(0, 5).map(r => [
                    r.subject, // changed from r.subject_name
                    `${r.obtained_marks}/${r.total_marks}`,
                    `<span style="color: ${getGradeColor(r.grade)}; font-weight: bold;">${r.grade}</span>`,
                    formatDate(r.test_date)
                ])
            );
        }

        // Top Courses
        if (courses && courses.length > 0) {
            html += '<h3>My Courses</h3>';
            html += '<div class="courses-grid">';
            courses.slice(0, 3).forEach(course => {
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
        html += createStatCard('Pending Attendance', 'Mark Attendance', 'warning');
        html += createStatCard('Grade Submissions', 'Submit Grades', 'info');

        html += '</div>';

        // Quick Links
        html += `
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-top: 30px;">
                <div class="card">
                    <div class="card-header">
                        <h3>Quick Actions</h3>
                    </div>
                    <div class="card-body">
                        <button class="btn btn-primary btn-block" onclick="navigateToPage('attendance')">Mark Attendance</button>
                        <button class="btn btn-primary btn-block" style="margin-top: 10px;" onclick="navigateToPage('results')">Submit Results</button>
                    </div>
                </div>
            </div>
        `;

        dashboardContent.innerHTML = html;

    } catch (err) {
        error('Teacher dashboard error:', err);
        dashboardContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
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
        let html = '<div class="dashboard-grid">';

        html += createStatCard('Children Enrolled', '1', 'primary');
        html += createStatCard('Average Attendance', '95%', 'success');
        html += createStatCard('Pending Fees', '₹ 0', 'success');
        html += createStatCard('Recent Grade', 'A', 'primary');

        html += '</div>';

        html += `
            <div style="margin-top: 30px;">
                <div class="card">
                    <div class="card-header">
                        <h3>Child's Performance</h3>
                    </div>
                    <div class="card-body">
                        <p>View your child's academic progress and attendance records.</p>
                        <button class="btn btn-primary" onclick="navigateToPage('results')">View Results</button>
                    </div>
                </div>
            </div>
        `;

        dashboardContent.innerHTML = html;

    } catch (err) {
        error('Parent dashboard error:', err);
        dashboardContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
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
        let html = '<div class="dashboard-grid">';

        html += createStatCard('Total Students', '0', 'primary');
        html += createStatCard('Pending Admissions', '0', 'warning');
        html += createStatCard('Pending Payments', '₹ 0', 'danger');
        html += createStatCard('Active Courses', '0', 'success');

        html += '</div>';

        html += `
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-top: 30px;">
                <div class="card">
                    <div class="card-header">
                        <h3>Admin Functions</h3>
                    </div>
                    <div class="card-body">
                        <ul style="list-style: none;">
                            <li><a href="#" onclick="navigateToPage('students'); return false;">Manage Students</a></li>
                            <li><a href="#" onclick="navigateToPage('courses'); return false;">Manage Courses</a></li>
                            <li><a href="#" onclick="navigateToPage('payments'); return false;">View Payments</a></li>
                        </ul>
                    </div>
                </div>
            </div>
        `;

        dashboardContent.innerHTML = html;

    } catch (err) {
        error('Admin dashboard error:', err);
        dashboardContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}
