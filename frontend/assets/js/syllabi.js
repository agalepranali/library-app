// ============================================
// SYLLABI MODULE
// ============================================

async function initSyllabi() {
    const syllabiContent = document.getElementById('syllabiContent');
    syllabiContent.innerHTML = '<div class="loading-spinner active" style="position:static; background:none;"><div class="spinner" style="border-top-color:var(--primary-color)"></div></div>';

    try {
        const syllabi = await AcademicAPI.getSyllabi();
        renderSyllabiList(syllabi);

        // Add "Add Syllabus" button for Admin
        const user = Auth.getCurrentUser();
        if (user.role === 'admin' && !document.getElementById('addSyllabusBtn')) {
            const headerActions = document.querySelector('.header-actions');
            if (headerActions) {
                const addBtn = document.createElement('button');
                addBtn.id = 'addSyllabusBtn';
                addBtn.className = 'btn btn-primary';
                addBtn.innerHTML = 'Add New Syllabus';
                addBtn.onclick = showAddSyllabusModal;
                headerActions.appendChild(addBtn);
            }
        }
    } catch (err) {
        error('Syllabi loading error:', err);
        syllabiContent.innerHTML = createEmptyState('📑', 'Error', 'Failed to load syllabi.');
    }
}

function renderSyllabiList(syllabi) {
    const syllabiContent = document.getElementById('syllabiContent');

    if (!syllabi || syllabi.length === 0) {
        syllabiContent.innerHTML = createEmptyState('📑', 'No Syllabi', 'There are no syllabi available at the moment.');
        return;
    }

    const headers = ['Course', 'Version', 'Effective From', 'File'];
    const rows = syllabi.map(s => [
        `<strong>${escapeHtml(s.course_name)}</strong>`,
        escapeHtml(s.version),
        formatDate(s.effective_from),
        s.pdf_url ? `<a href="${s.pdf_url}" target="_blank" class="text-primary">View PDF</a>` : 'No File'
    ]);

    const user = Auth.getCurrentUser();
    const actions = (user.role === 'admin') ? [
        { type: 'edit', label: 'Edit', onClick: 'editSyllabus' },
        { type: 'delete', label: 'Delete', onClick: 'deleteSyllabus' }
    ] : [
        { type: 'view', label: 'View', onClick: 'viewSyllabus' }
    ];

    syllabiContent.innerHTML = createDataTable(headers, rows, actions);

    // Store globally for handlers
    window.allSyllabi = syllabi;
}

async function showAddSyllabusModal() {
    try {
        API.showLoading();
        const courses = await StudentAPI.getCourses();
        API.hideLoading();

        const courseOptions = courses.map(c => ({ value: c.id, label: c.name }));

        const fields = [
            { id: 'course_id', name: 'course_id', label: 'Course', type: 'select', required: true, options: courseOptions },
            { id: 'version', name: 'version', label: 'Version', value: '1.0' },
            { id: 'effective_from', name: 'effective_from', label: 'Effective From', type: 'date', value: new Date().toISOString().split('T')[0] },
            { id: 'pdf_file', name: 'pdf_file', label: 'Syllabus PDF', type: 'file', required: true },
            { id: 'content', name: 'content', label: 'Summary / Content', type: 'textarea' }
        ];

        const formHtml = createForm(fields, 'Add Syllabus', 'addSyllabusForm');
        showModal('Add New Syllabus', formHtml);

        const form = document.getElementById('addSyllabusForm');
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(form);

            try {
                API.showLoading();
                await AcademicAPI.createSyllabus(formData);
                showToast('Syllabus added successfully', 'success');
                closeModal();
                initSyllabi();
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

async function editSyllabus(index) {
    const s = window.allSyllabi[index];
    if (!s) return;

    const fields = [
        { id: 'version', name: 'version', label: 'Version', value: s.version },
        { id: 'effective_from', name: 'effective_from', label: 'Effective From', type: 'date', value: s.effective_from },
        { id: 'pdf_file', name: 'pdf_file', label: 'Update PDF (Optional)', type: 'file' },
        { id: 'content', name: 'content', label: 'Summary / Content', type: 'textarea', value: s.content }
    ];

    const formHtml = createForm(fields, 'Update Syllabus', 'editSyllabusForm');
    showModal(`Edit Syllabus - ${s.course_name}`, formHtml);

    const form = document.getElementById('editSyllabusForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);

        try {
            API.showLoading();
            await AcademicAPI.updateSyllabus(s.id, formData);
            showToast('Syllabus updated successfully', 'success');
            closeModal();
            initSyllabi();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });
}

async function deleteSyllabus(index) {
    const s = window.allSyllabi[index];
    if (!s) return;

    const confirmed = await showConfirmDialog(`Are you sure you want to delete the syllabus for ${s.course_name}?`);
    if (!confirmed) return;

    try {
        API.showLoading();
        await AcademicAPI.deleteSyllabus(s.id);
        showToast('Syllabus deleted', 'success');
        initSyllabi();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        API.hideLoading();
    }
}

function viewSyllabus(index) {
    const s = window.allSyllabi[index];
    if (s && s.pdf_url) {
        window.open(s.pdf_url, '_blank');
    } else {
        showToast('No PDF available for this syllabus', 'info');
    }
}
