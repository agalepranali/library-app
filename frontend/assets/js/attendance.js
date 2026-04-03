// ============================================
// ATTENDANCE MODULE
// ============================================

async function initAttendance() {
    const user = Auth.getCurrentUser();
    const role = user?.role;
    const attendanceContent = document.getElementById('attendanceContent');
    attendanceContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        const isAdminOrTeacher = role === 'admin' || role === 'teacher';

        // Generate 50 rows of dummy data for demonstration
        const subjects = ['Mathematics', 'Physics', 'Chemistry', 'Biology', 'English', 'Computer Science'];
        const statuses = ['present', 'present', 'present', 'absent', 'late', 'leave'];
        const studentNames = ['Amit Kumar', 'Priya Singh', 'Rahul Verma', 'Sneha Gupta', 'Vikram Rathore', 'Anjali Devi'];

        const dummyAttendance = [];
        const today = new Date();

        for (let i = 0; i < 15; i++) {
            const date = new Date();
            date.setDate(today.getDate() - i);

            dummyAttendance.push({
                id: `dummy-${i}`,
                student: studentNames[Math.floor(Math.random() * studentNames.length)],
                subject: subjects[Math.floor(Math.random() * subjects.length)],
                date: date.toISOString().split('T')[0],
                status: statuses[Math.floor(Math.random() * statuses.length)],
                notes: i % 10 === 0 ? 'Medical leave requested' : (i % 7 === 0 ? 'Late by 10 mins' : '')
            });
        }

        const attendance = dummyAttendance;
        let html = '';

        if (isAdminOrTeacher) {
            html += `
                <div class="page-header mb-4">
                    <div class="header-main">
                        <h2 class="section-title">Attendance Management (Demo Data)</h2>
                        <p class="text-muted">Viewing ${attendance.length} sample attendance records for UI testing.</p>
                    </div>
                    <div class="header-actions">
                        <button class="btn btn-primary" onclick="showMarkAttendanceModal()">
                            <span class="icon">➕</span> Mark Attendance
                        </button>
                    </div>
                </div>
            `;
        }

        // Calculate statistics for students
        if (!isAdminOrTeacher) {
            const totalClasses = attendance.length;
            const presentCount = attendance.filter(a => a.status === 'present').length;
            const attendancePercent = ((presentCount / totalClasses) * 100).toFixed(1);

            html += '<div class="attendance-stats">';
            html += createStatCard('Total Classes', totalClasses, 'primary');
            html += createStatCard('Present', presentCount, 'success');
            html += createStatCard('Attendance %', attendancePercent + '%',
                attendancePercent >= 75 ? 'success' : 'danger');
            html += '</div>';

            html += '<h3>My Attendance History</h3>';
            html += createTable(
                ['Date', 'Subject', 'Status', 'Notes'],
                attendance.slice(0, 25).map(a => [
                    formatDate(a.date),
                    a.subject,
                    getStatusBadge(a.status),
                    a.notes || '-'
                ])
            );
        } else {
            // Admin/Teacher Table
            html += createDataTable(
                ['Student', 'Subject', 'Date', 'Status', 'Notes'],
                attendance.map(a => [
                    a.student,
                    a.subject,
                    formatDate(a.date),
                    getStatusBadge(a.status),
                    a.notes || '-'
                ])
            );
        }

        attendanceContent.innerHTML = html;

    } catch (err) {
        error('Attendance loading error:', err);
        attendanceContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}

async function showMarkAttendanceModal() {
    try {
        const [students, courses, allSubjects] = await Promise.all([
            AdminAPI.getStudents(),
            StudentAPI.getCourses(),
            StudentAPI.getSubjects()  // fetch all subjects irrespective of course
        ]);

        if (students.length === 0) {
            showToast('No students found to mark attendance for.', 'warning');
            return;
        }

        if (courses.length === 0) {
            showToast('No courses found. Please create a course first.', 'warning');
            return;
        }

        // We'll need subjects too; they can come from allSubjects or be
        // filtered by a chosen course.  Admin complained that the earlier form
        // forced a course choice before showing subjects, so subject dropdown
        // is always available now.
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
                label: 'Course (optional)',
                type: 'select',
                required: false,
                options: [{ value: '', label: 'Any Course' }, ...courses.map(c => ({ value: c.id, label: c.name }))]
            },
            {
                id: 'subject_id',
                name: 'subject_id',
                label: 'Subject',
                type: 'select',
                required: true,
                options: [{ value: '', label: 'Select Subject' }],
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

        // Handle course change to update subject list (filtering allSubjects)
        const courseSelect = document.getElementById('course_id');
        const subjectSelect = document.getElementById('subject_id');

        function populateSubjects(list) {
            if (!list || list.length === 0) {
                subjectSelect.innerHTML = '<option value="">No subjects available</option>';
                return;
            }
            subjectSelect.innerHTML = '<option value="">Select Subject</option>' +
                list.map(s => `<option value="${s.id}">${s.name}</option>`).join('');
        }

        populateSubjects(allSubjects);

        courseSelect.addEventListener('change', () => {
            const courseId = courseSelect.value;
            if (!courseId) {
                populateSubjects(allSubjects);
                return;
            }
            const filtered = allSubjects.filter(s => s.course === courseId);
            populateSubjects(filtered);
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

