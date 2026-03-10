// ============================================
// STUDY NOTES MODULE
// ============================================

async function initNotes() {
    const notesContent = document.getElementById('notesContent');
    notesContent.innerHTML = '<div class="loading-spinner active" style="position:static; background:none;"><div class="spinner" style="border-top-color:var(--primary-color)"></div></div>';

    try {
        const notes = await AcademicAPI.getNotes();
        renderNotesList(notes);

        // Add "Add Note" button for Admin/Teacher
        const user = Auth.getCurrentUser();
        if ((user.role === 'admin' || user.role === 'teacher') && !document.getElementById('addNoteBtn')) {
            const headerActions = document.querySelector('.header-actions');
            if (headerActions) {
                const addBtn = document.createElement('button');
                addBtn.id = 'addNoteBtn';
                addBtn.className = 'btn btn-primary';
                addBtn.innerHTML = 'Upload New Note';
                addBtn.onclick = showAddNoteModal;
                headerActions.appendChild(addBtn);
            }
        }
    } catch (err) {
        error('Notes loading error:', err);
        notesContent.innerHTML = createEmptyState('📝', 'Error', 'Failed to load study notes.');
    }
}

function renderNotesList(notes) {
    const notesContent = document.getElementById('notesContent');

    if (!notes || notes.length === 0) {
        notesContent.innerHTML = createEmptyState('📝', 'No Notes', 'There are no study notes available at the moment.');
        return;
    }

    const headers = ['Title', 'Subject', 'Type', 'Status'];
    const rows = notes.map(n => [
        `<strong>${escapeHtml(n.title)}</strong>`,
        escapeHtml(n.subject_name),
        escapeHtml(n.content_type.toUpperCase()),
        getStatusBadge(n.is_published ? 'active' : 'inactive')
    ]);

    const user = Auth.getCurrentUser();
    const actions = (user.role === 'admin' || user.role === 'teacher') ? [
        { type: 'view', label: 'Download', onClick: 'downloadNote' },
        { type: 'edit', label: 'Edit', onClick: 'editNote' },
        { type: 'delete', label: 'Delete', onClick: 'deleteNote' }
    ] : [
        { type: 'view', label: 'Download', onClick: 'downloadNote' }
    ];

    notesContent.innerHTML = createDataTable(headers, rows, actions);

    // Store globally for handlers
    window.allNotes = notes;
}

async function showAddNoteModal() {
    try {
        API.showLoading();
        // Since we need to pick a subject, we should list courses and then subjects
        const courses = await StudentAPI.getCourses();
        API.hideLoading();

        // This is a simplified approach, usually we would have a cascading dropdown
        // For now, let's just get all subjects if possible, or pick from first course
        if (courses.length === 0) {
            showToast('No courses available to add notes to', 'error');
            return;
        }

        const subjects = await AcademicAPI.getCourseSubjects(courses[0].id);
        const subjectOptions = subjects.map(s => ({ value: s.id, label: `${s.name} (${courses[0].name})` }));

        const fields = [
            { id: 'subject_id', name: 'subject_id', label: 'Subject', type: 'select', required: true, options: subjectOptions },
            { id: 'title', name: 'title', label: 'Title', required: true, placeholder: 'e.g. Chapter 1: Introduction' },
            {
                id: 'content_type', name: 'content_type', label: 'Content Type', type: 'select',
                options: [
                    { value: 'pdf', label: 'PDF Document' },
                    { value: 'video', label: 'Video Link' },
                    { value: 'document', label: 'Word Document' },
                    { value: 'image', label: 'Image/Diagram' },
                    { value: 'link', label: 'External Link' }
                ]
            },
            { id: 'file', name: 'file', label: 'File (for PDF/Doc/Image)', type: 'file' },
            { id: 'external_link', name: 'external_link', label: 'Link (for Video/External)', placeholder: 'https://...' },
            { id: 'description', name: 'description', label: 'Description', type: 'textarea' },
            {
                id: 'is_published', name: 'is_published', label: 'Publish to Students', type: 'select',
                options: [
                    { value: 'true', label: 'Yes, publish now' },
                    { value: 'false', label: 'No, save as draft' }
                ]
            }
        ];

        const formHtml = createForm(fields, 'Upload Note', 'addNoteForm');
        showModal('Upload Study Note', formHtml);

        const form = document.getElementById('addNoteForm');
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(form);

            try {
                API.showLoading();
                await AcademicAPI.createNote(formData);
                showToast('Note uploaded successfully', 'success');
                closeModal();
                initNotes();
            } catch (err) {
                showToast(err.message, 'error');
            } finally {
                API.hideLoading();
            }
        });
    } catch (err) {
        API.hideLoading();
        showToast('Error loading subjects: ' + err.message, 'error');
    }
}

async function editNote(index) {
    const note = window.allNotes[index];
    if (!note) return;

    const fields = [
        { id: 'title', name: 'title', label: 'Title', required: true, value: note.title },
        {
            id: 'content_type', name: 'content_type', label: 'Content Type', type: 'select', value: note.content_type,
            options: [
                { value: 'pdf', label: 'PDF Document' },
                { value: 'video', label: 'Video Link' },
                { value: 'document', label: 'Word Document' },
                { value: 'image', label: 'Image/Diagram' },
                { value: 'link', label: 'External Link' }
            ]
        },
        { id: 'file', name: 'file', label: 'Update File (Optional)', type: 'file' },
        { id: 'external_link', name: 'external_link', label: 'Link', value: note.external_link },
        { id: 'description', name: 'description', label: 'Description', type: 'textarea', value: note.description },
        {
            id: 'is_published', name: 'is_published', label: 'Status', type: 'select', value: note.is_published ? 'true' : 'false',
            options: [
                { value: 'true', label: 'Published' },
                { value: 'false', label: 'Draft / Hidden' }
            ]
        }
    ];

    const formHtml = createForm(fields, 'Update Note', 'editNoteForm');
    showModal(`Edit Note: ${note.title}`, formHtml);

    const form = document.getElementById('editNoteForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);

        try {
            API.showLoading();
            await AcademicAPI.updateNote(note.id, formData);
            showToast('Note updated successfully', 'success');
            closeModal();
            initNotes();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });
}

async function deleteNote(index) {
    const note = window.allNotes[index];
    if (!note) return;

    const confirmed = await showConfirmDialog(`Are you sure you want to delete "${note.title}"?`);
    if (!confirmed) return;

    try {
        API.showLoading();
        await AcademicAPI.deleteNote(note.id);
        showToast('Note deleted successfully', 'success');
        initNotes();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        API.hideLoading();
    }
}

function downloadNote(index) {
    const note = window.allNotes[index];
    if (note && note.file_url) {
        window.open(note.file_url, '_blank');
    } else if (note && note.external_link) {
        window.open(note.external_link, '_blank');
    } else {
        showToast('No file or link available for this note', 'info');
    }
}
