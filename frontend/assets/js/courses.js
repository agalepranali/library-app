// ============================================
// COURSES MODULE
// ============================================

async function initCourses() {
    // Attach event listener to add button immediately
    const addBtn = document.getElementById('addCourseBtn');
    if (addBtn) {
        addBtn.onclick = showAddCourseModal;
    }

    const coursesContent = document.getElementById('coursesContent');
    coursesContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        const user = Auth.getCurrentUser();
        let courses = [];

        if (user.role === 'student') {
            const admission = await StudentAPI.getAdmission().catch(() => null);
            if (admission && admission.course) {
                courses = [admission.course];
            }
        } else {
            courses = await StudentAPI.getCourses();
        }

        if (!courses || courses.length === 0) {
            coursesContent.innerHTML = createEmptyState(
                '📚',
                'No Courses',
                'You are not enrolled in any courses yet.'
            );
            return;
        }

        let html = '<div class="courses-grid">';
        courses.forEach(course => {
            html += createCourseCard(course);
        });
        html += '</div>';

        // Add Course Management Table for Admin
        if (user.role === 'admin') {
            html += '<div class="mt-20"><h3>Manage Courses</h3>';
            const headers = ['Code', 'Name', 'Level', 'Fee', 'Seats'];
            const rows = courses.map(c => [
                c.code,
                `<strong>${c.name}</strong>`,
                c.level.replace('_', ' ').toUpperCase(),
                formatCurrency(c.annual_fee),
                `${c.available_seats}/${c.total_seats}`
            ]);
            const actions = [
                { type: 'edit', label: 'Edit', onClick: 'editCourse' },
                { type: 'delete', label: 'Delete', onClick: 'deleteCourse' }
            ];
            html += createDataTable(headers, rows, actions);
            html += '</div>';

            // Store courses globally for action handlers
            window.allCourses = courses;
        }

        coursesContent.innerHTML = html;

        // Attach event listener to add button
        const addBtn = document.getElementById('addCourseBtn');
        if (addBtn) {
            addBtn.onclick = showAddCourseModal;
        }

    } catch (err) {
        error('Courses loading error:', err);
        coursesContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}

function showAddCourseModal() {
    const fields = [
        { id: 'code', name: 'code', label: 'Course Code', required: true, placeholder: 'e.g. C10-ENG' },
        { id: 'name', name: 'name', label: 'Course Name', required: true, placeholder: 'e.g. Class 10 - English' },
        {
            id: 'level', name: 'level', label: 'Level', type: 'select',
            options: [
                { value: 'primary', label: 'Primary' },
                { value: 'secondary', label: 'Secondary' },
                { value: 'higher_secondary', label: 'Higher Secondary' },
                { value: 'undergraduate', label: 'Undergraduate' },
                { value: 'postgraduate', label: 'Postgraduate' },
                { value: 'other', label: 'Other' }
            ]
        },
        {
            id: 'medium', name: 'medium', label: 'Medium', type: 'select',
            options: [
                { value: 'english', label: 'English' },
                { value: 'hindi', label: 'Hindi' },
                { value: 'marathi', label: 'Marathi' },
                { value: 'other', label: 'Other' }
            ]
        },
        { id: 'description', name: 'description', label: 'Description', type: 'textarea' },
        { id: 'duration_months', name: 'duration_months', label: 'Duration (Months)', type: 'number', value: 12 },
        { id: 'total_seats', name: 'total_seats', label: 'Total Seats', type: 'number', value: 40 },
        { id: 'annual_fee', name: 'annual_fee', label: 'Annual Fee', type: 'number', placeholder: '0.00' }
    ];

    const formHtml = createForm(fields, 'Create Course', 'addCourseForm');
    showModal('Add New Course', formHtml);

    const form = document.getElementById('addCourseForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            API.showLoading();
            await AdminAPI.createCourse(data);
            showToast('Course created successfully', 'success');
            closeModal();
            await initCourses();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });
}

async function editCourse(index) {
    const course = window.allCourses[index];
    if (!course) return;

    const fields = [
        { id: 'code', name: 'code', label: 'Course Code', required: true, value: course.code },
        { id: 'name', name: 'name', label: 'Course Name', required: true, value: course.name },
        {
            id: 'level', name: 'level', label: 'Level', type: 'select', value: course.level,
            options: [
                { value: 'primary', label: 'Primary' },
                { value: 'secondary', label: 'Secondary' },
                { value: 'higher_secondary', label: 'Higher Secondary' },
                { value: 'undergraduate', label: 'Undergraduate' },
                { value: 'postgraduate', label: 'Postgraduate' },
                { value: 'other', label: 'Other' }
            ]
        },
        { id: 'description', name: 'description', label: 'Description', type: 'textarea', value: course.description },
        { id: 'duration_months', name: 'duration_months', label: 'Duration (Months)', type: 'number', value: course.duration_months },
        { id: 'total_seats', name: 'total_seats', label: 'Total Seats', type: 'number', value: course.total_seats },
        { id: 'annual_fee', name: 'annual_fee', label: 'Annual Fee', type: 'number', value: course.annual_fee }
    ];

    const formHtml = createForm(fields, 'Update Course', 'editCourseForm');
    showModal(`Edit Course: ${course.name}`, formHtml);

    const form = document.getElementById('editCourseForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            API.showLoading();
            await AdminAPI.updateCourse(course.id, data);
            showToast('Course updated successfully', 'success');
            closeModal();
            await initCourses();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });
}

async function deleteCourse(index) {
    const course = window.allCourses[index];
    if (!course) return;

    const confirmed = await showConfirmDialog(`Are you sure you want to delete ${course.name}?`);
    if (!confirmed) return;

    try {
        API.showLoading();
        await AdminAPI.deleteCourse(course.id);
        showToast('Course deleted successfully', 'success');
        await initCourses();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        API.hideLoading();
    }
}

function viewCourseDetail(courseId) {
    log('Viewing course:', courseId);
    showToast('Course details coming soon!', 'info');
}
