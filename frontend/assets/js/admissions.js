// ============================================
// ADMISSIONS MODULE
// ============================================

async function initAdmissions() {
    // Attach event listener to apply button immediately
    const applyBtn = document.getElementById('applyAdmissionBtn');
    if (applyBtn) {
        applyBtn.onclick = showApplyAdmissionModal;
    }

    const admissionsContent = document.getElementById('admissionsContent');
    admissionsContent.innerHTML = '<div class="loading-spinner active" style="position:static; background:none;"><div class="spinner" style="border-top-color:var(--primary-color)"></div></div>';

    try {
        const admissions = await StudentAPI.getAdmissions();
        renderAdmissionsList(admissions);

    } catch (err) {
        error('Admissions loading error:', err);
        admissionsContent.innerHTML = createEmptyState('🎓', 'Error', 'Failed to load admissions.');
    }
}

async function showApplyAdmissionModal() {
    try {
        API.showLoading();
        const courses = await StudentAPI.getCourses();
        API.hideLoading();

        if (!courses || courses.length === 0) {
            showToast('No courses available for admission!', 'error');
            return;
        }

        const courseOptions = courses.map(c => ({ value: c.id, label: `${c.name} (${c.code})` }));
        const user = Auth.getCurrentUser();

        const fields = [
            {
                id: 'course_id', name: 'course_id', label: 'Select Course', type: 'select',
                required: true, options: courseOptions
            },
            { id: 'first_name', name: 'first_name', label: 'First Name', required: true, value: user.first_name || '' },
            { id: 'last_name', name: 'last_name', label: 'Last Name', required: true, value: user.last_name || '' },
            { id: 'email', name: 'email', label: 'Email Address', type: 'email', required: true, value: user.email || '' },
            { id: 'phone', name: 'phone', label: 'Contact Number', required: true, placeholder: 'e.g. 9876543210' },
            {
                id: 'admission_type', name: 'admission_type', label: 'Type', type: 'select',
                options: [
                    { value: 'new', label: 'New Admission' },
                    { value: 'transfer', label: 'Transfer' },
                    { value: 'readmission', label: 'Re-admission' }
                ]
            }
        ];

        const formHtml = createForm(fields, 'Submit Application', 'applyAdmissionForm');
        showModal('Apply for Admission', formHtml);

        const form = document.getElementById('applyAdmissionForm');
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            try {
                API.showLoading();
                await StudentAPI.applyAdmission(data);
                showToast('Admission application submitted!', 'success');
                closeModal();
                await initAdmissions();
            } catch (err) {
                showToast(err.message, 'error');
            } finally {
                API.hideLoading();
            }
        });

    } catch (err) {
        API.hideLoading();
        showToast('Error loading courses: ' + err.message, 'error');
    }
}

function renderAdmissionsList(admissions) {
    const admissionsContent = document.getElementById('admissionsContent');

    if (!admissions || admissions.length === 0) {
        admissionsContent.innerHTML = createEmptyState('🎓', 'No Admissions', 'There are no admission applications available at the moment.');
        return;
    }

    const headers = ['Applicant Name', 'Course', 'Email', 'Application Date', 'Status'];
    const rows = admissions.map(a => [
        `<strong>${escapeHtml((a.first_name || '') + ' ' + (a.last_name || ''))}</strong>`,
        escapeHtml(a.course_name || 'N/A'),
        escapeHtml(a.email_address || 'N/A'),
        formatDate(a.admission_date),
        getStatusBadge(a.status)
    ]);

    const user = Auth.getCurrentUser();
    const isAdmin = user.role === 'admin';
    const isAdminOrTeacher = isAdmin || user.role === 'teacher';

    const actions = isAdminOrTeacher ? [
        { type: 'view', label: 'View', onClick: 'viewAdmission' },
        { type: 'edit', label: 'Process', onClick: 'processAdmission' },
        ...(isAdmin ? [{ type: 'delete', label: 'Delete', onClick: 'deleteAdmission' }] : [])
    ] : [];

    admissionsContent.innerHTML = createDataTable(headers, rows, actions);

    // Store globally for action handlers
    window.allAdmissions = admissions;
}

function viewAdmission(index) {
    const admission = window.allAdmissions[index];
    if (!admission) return;

    const content = `
        <div class="admission-details">
            <p><strong>Name:</strong> ${escapeHtml(admission.first_name + ' ' + admission.last_name)}</p>
            <p><strong>Email:</strong> ${escapeHtml(admission.email_address)}</p>
            <p><strong>Phone:</strong> ${escapeHtml(admission.contact_number)}</p>
            <p><strong>Course:</strong> ${escapeHtml(admission.course_name)}</p>
            <p><strong>Type:</strong> ${escapeHtml(admission.admission_type)}</p>
            <p><strong>Status:</strong> ${getStatusBadge(admission.status)}</p>
            <p><strong>Application Date:</strong> ${formatDate(admission.admission_date)}</p>
            ${admission.rejection_reason ? `<p class="text-danger"><strong>Rejection Reason:</strong> ${escapeHtml(admission.rejection_reason)}</p>` : ''}
        </div>
    `;
    showModal('Admission Details', content);
}

function processAdmission(index) {
    const admission = window.allAdmissions[index];
    if (!admission) return;

    if (admission.status !== 'pending') {
        showToast(`This application is already ${admission.status}`, 'info');
        return;
    }

    const content = `
        <div class="p-20">
            <p>Process admission for <strong>${escapeHtml(admission.first_name + ' ' + admission.last_name)}</strong>?</p>
            <div class="mt-20 flex gap-10">
                <button class="btn btn-success" onclick="approveAdmission('${admission.id}')">Approve</button>
                <button class="btn btn-danger" onclick="promptRejectAdmission('${admission.id}')">Reject</button>
            </div>
        </div>
    `;
    showModal('Process Admission', content);
}

async function approveAdmission(admissionId) {
    try {
        const confirmed = await showConfirmDialog('Are you sure you want to APPROVE this admission?');
        if (!confirmed) return;

        API.showLoading();
        await AdminAPI.approveAdmission(admissionId);
        showToast('Admission approved successfully!', 'success');
        closeModal();
        initAdmissions();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        API.hideLoading();
    }
}

async function promptRejectAdmission(admissionId) {
    const reason = prompt('Please enter the reason for rejection:');
    if (reason === null) return; // Cancelled
    if (!reason.trim()) {
        showToast('Rejection reason is required', 'error');
        return;
    }

    try {
        API.showLoading();
        await AdminAPI.rejectAdmission(admissionId, reason);
        showToast('Admission rejected', 'warning');
        closeModal();
        initAdmissions();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        API.hideLoading();
    }
}

async function deleteAdmission(index) {
    const admission = window.allAdmissions[index];
    if (!admission) return;

    const name = escapeHtml((admission.first_name || '') + ' ' + (admission.last_name || '')).trim();
    const confirmed = await showConfirmDialog(
        `Permanently delete the admission for "${name}"?\n\nThis action cannot be undone.`
    );
    if (!confirmed) return;

    try {
        API.showLoading();
        await AdminAPI.deleteAdmission(admission.id);
        showToast(`Admission for ${name} deleted successfully.`, 'success');
        closeModal();
        initAdmissions();
    } catch (err) {
        showToast(err.message || 'Failed to delete admission.', 'error');
    } finally {
        API.hideLoading();
    }
}
