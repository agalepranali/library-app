// ============================================
// ATTENDANCE MODULE
// ============================================

async function initAttendance() {
    const user = Auth.getCurrentUser();
    const role = user?.role;
    const attendanceContent = document.getElementById('attendanceContent');
    attendanceContent.innerHTML = '<div class="loading-spinner active" style="position:static; background:none;"><div class="spinner" style="border-top-color:var(--primary-color)"></div></div>';

    try {
        const isAdminOrTeacher = role === 'admin' || role === 'teacher';

        let attendance = [];
        if (isAdminOrTeacher) {
            const data = await TeacherAPI.getAttendance();
            attendance = Array.isArray(data) ? data : (data?.results || []);
        } else {
            const data = await StudentAPI.getAttendance();
            attendance = Array.isArray(data) ? data : (data?.results || []);
        }

        let html = '';

        if (isAdminOrTeacher) {
            html += `
                <div class="page-header mb-4">
                    <div class="header-main">
                        <h2 class="section-title">Attendance Management</h2>
                        <p class="text-muted">${attendance.length} attendance record${attendance.length !== 1 ? 's' : ''} found.</p>
                    </div>
                    <div class="header-actions">
                        <button class="btn btn-primary" onclick="showMarkAttendanceModal()">
                            <span class="icon">➕</span> Mark Attendance
                        </button>
                    </div>
                </div>
            `;

            if (attendance.length === 0) {
                html += createEmptyState('📅', 'No Records Yet', 'No attendance records found. Use "Mark Attendance" to add the first record.');
            } else {
                html += createDataTable(
                    ['Student', 'Subject', 'Date', 'Status', 'Notes'],
                    attendance.map(a => [
                        escapeHtml(a.student_name || a.student || '—'),
                        escapeHtml(a.subject_name || a.subject || '—'),
                        formatDate(a.date),
                        getStatusBadge(a.status),
                        escapeHtml(a.notes || a.remarks || '—')
                    ])
                );
            }
        } else {
            // Student view with statistics
            const totalClasses = attendance.length;
            const presentCount = attendance.filter(a => a.status === 'present').length;
            const attendancePercent = totalClasses > 0 ? ((presentCount / totalClasses) * 100).toFixed(1) : 0;

            html += '<div class="attendance-stats" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:20px;margin-bottom:32px;">';
            html += createStatCard('Total Classes', totalClasses, 'primary');
            html += createStatCard('Present', presentCount, 'success');
            html += createStatCard('Attendance %', attendancePercent + '%',
                attendancePercent >= 75 ? 'success' : 'danger');
            html += '</div>';

            if (attendance.length === 0) {
                html += createEmptyState('📅', 'No Attendance Records', 'Your attendance records will appear here once your teacher starts marking attendance.');
            } else {
                html += '<h3 style="margin-bottom:16px;font-size:18px;font-weight:700;">My Attendance History</h3>';
                html += createTable(
                    ['Date', 'Subject', 'Status', 'Notes'],
                    attendance.map(a => [
                        formatDate(a.date),
                        escapeHtml(a.subject_name || a.subject || '—'),
                        getStatusBadge(a.status),
                        escapeHtml(a.notes || a.remarks || '—')
                    ])
                );
            }
        }

        attendanceContent.innerHTML = html;

    } catch (err) {
        error('Attendance loading error:', err);
        attendanceContent.innerHTML = createEmptyState('⚠️', 'Could Not Load Attendance', err.message || 'Please check your connection and try again.');
    }
}

async function showMarkAttendanceModal() {
    try {
        const [students, courses] = await Promise.all([
            AdminAPI.getStudents(),
            StudentAPI.getCourses()
        ]);

        if (students.length === 0) {
            showToast('No students found to mark attendance for.', 'warning');
            return;
        }

        if (courses.length === 0) {
            showToast('No courses found. Please create a course first.', 'warning');
            return;
        }

        // We'll need subjects too, but they depend on the course.
        // For simplicity in this modal, we'll let them select a course first.
        const fields = [
            {
                id: 'student_id',
                name: 'student_id',
                label: 'Select Student',
                type: 'select',
                required: true,
                options: students.map(s => ({
                    value: s.id,
                    label: `${s.first_name} ${s.last_name} (${s.username})`
                }))
            },
            {
                id: 'course_id',
                name: 'course_id',
                label: 'Course',
                type: 'select',
                required: true,
                options: [{ value: '', label: 'Select Course' }, ...courses.map(c => ({ value: c.id, label: c.name }))]
            },
            {
                id: 'subject_id',
                name: 'subject_id',
                label: 'Subject',
                type: 'select',
                required: true,
                options: [{ value: '', label: 'Select a course first' }],
                conditional: { field: 'course_id', value: 'not_empty' }
            },
            {
                id: 'date',
                name: 'date',
                label: 'Date',
                type: 'date',
                required: true,
                value: new Date().toISOString().split('T')[0]
            },
            {
                id: 'status',
                name: 'status',
                label: 'Status',
                type: 'select',
                required: true,
                value: 'present',
                options: [
                    { value: 'present', label: 'Present' },
                    { value: 'absent', label: 'Absent' },
                    { value: 'leave', label: 'Leave' },
                    { value: 'late', label: 'Late' }
                ]
            },
            {
                id: 'notes',
                name: 'notes',
                label: 'Remarks (Optional)',
                type: 'textarea',
                placeholder: 'Any specific notes about this record...'
            }
        ];

        showModal('Mark Attendance', createForm(fields, 'Save Attendance', 'attendanceForm'));

        // Handle course change to update subjects
        const courseSelect = document.getElementById('course_id');
        const subjectSelect = document.getElementById('subject_id');

        courseSelect.addEventListener('change', async () => {
            const courseId = courseSelect.value;
            if (!courseId) {
                subjectSelect.innerHTML = '<option value="">Select a course first</option>';
                return;
            }

            try {
                subjectSelect.innerHTML = '<option value="">Loading subjects...</option>';
                const subjects = await StudentAPI.getSubjects(courseId);
                if (subjects.length === 0) {
                    subjectSelect.innerHTML = '<option value="">No subjects found for this course</option>';
                } else {
                    subjectSelect.innerHTML = subjects.map(s => `<option value="${s.id}">${s.name}</option>`).join('');
                }
            } catch (err) {
                subjectSelect.innerHTML = '<option value="">Error loading subjects</option>';
            }
        });

        const form = document.getElementById('attendanceForm');
        form.onsubmit = async (e) => {
            e.preventDefault();
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            try {
                await TeacherAPI.markAttendance(data);
                showToast('Attendance record saved successfully.', 'success');
                closeModal();
                initAttendance(); // Refresh list
            } catch (err) {
                showToast(err.message || 'Failed to save attendance.', 'error');
            }
        };

    } catch (err) {
        error('Error preparing attendance modal:', err);
        showToast('Failed to load form data.', 'error');
    }
}

