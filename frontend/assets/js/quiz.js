// ============================================
// QUIZ MODULE
// ============================================

async function initQuiz() {
    const quizContent = document.getElementById('quizContent');
    quizContent.innerHTML = '<div class="loading-spinner active" style="position:static; background:none;"><div class="spinner" style="border-top-color:var(--primary-color)"></div></div>';

    try {
        const quizzes = await QuizAPI.getQuizzes();
        renderQuizList(quizzes);

        // Add "Add Quiz" button for Admin
        const user = Auth.getCurrentUser();
        if (user.role === 'admin' && !document.getElementById('addQuizBtn')) {
            const headerActions = document.querySelector('.header-actions');
            if (headerActions) {
                const addBtn = document.createElement('button');
                addBtn.id = 'addQuizBtn';
                addBtn.className = 'btn btn-primary';
                addBtn.innerHTML = 'Create New Quiz';
                addBtn.onclick = showAddQuizModal;
                headerActions.appendChild(addBtn);
            }
        }
    } catch (err) {
        error('Quiz loading error:', err);
        quizContent.innerHTML = createEmptyState('⚠️', 'Error', 'Failed to load quizzes.');
    }
}

function renderQuizList(quizzes) {
    const quizContent = document.getElementById('quizContent');

    if (!quizzes || quizzes.length === 0) {
        quizContent.innerHTML = createEmptyState('❓', 'No Quizzes', 'There are no quizzes available at the moment.');
        return;
    }

    const headers = ['Title', 'Subject', 'Type', 'Questions', 'Status'];
    const rows = quizzes.map(q => [
        `<strong>${escapeHtml(q.title)}</strong>`,
        escapeHtml(q.subject_name),
        escapeHtml(q.quiz_type),
        q.total_questions,
        getStatusBadge(q.is_published ? 'published' : 'draft')
    ]);

    const user = Auth.getCurrentUser();
    const actions = (user.role === 'admin' || user.role === 'teacher') ? [
        { type: 'edit', label: 'Edit', onClick: 'editQuiz' },
        { type: 'delete', label: 'Delete', onClick: 'deleteQuiz' }
    ] : [
        { type: 'view', label: 'Attempt', onClick: 'attemptQuiz' }
    ];

    quizContent.innerHTML = createDataTable(headers, rows, actions);

    // Store globally for handlers
    window.allQuizzes = quizzes;
}

async function showAddQuizModal() {
    try {
        API.showLoading();
        const courses = await StudentAPI.getCourses();
        API.hideLoading();

        if (courses.length === 0) {
            showToast('No courses available to add quizzes to', 'error');
            return;
        }

        const subjects = await AcademicAPI.getCourseSubjects(courses[0].id);
        const subjectOptions = subjects.map(s => ({ value: s.id, label: `${s.name} (${courses[0].name})` }));

        const fields = [
            { id: 'title', name: 'title', label: 'Quiz Title', required: true, placeholder: 'e.g. Weekly Math Quiz' },
            { id: 'subject_id', name: 'subject_id', label: 'Subject', type: 'select', required: true, options: subjectOptions },
            {
                id: 'quiz_type', name: 'quiz_type', label: 'Quiz Type', type: 'select',
                options: [
                    { value: 'practice', label: 'Practice Quiz' },
                    { value: 'graded', label: 'Graded Quiz' },
                    { value: 'assignment', label: 'Assignment' },
                    { value: 'mock_test', label: 'Mock Test' }
                ]
            },
            {
                id: 'difficulty_level', name: 'difficulty_level', label: 'Difficulty', type: 'select',
                options: [
                    { value: 'easy', label: 'Easy' },
                    { value: 'medium', label: 'Medium' },
                    { value: 'hard', label: 'Hard' }
                ]
            },
            { id: 'total_questions', name: 'total_questions', label: 'Number of Questions', type: 'number', value: 10 },
            { id: 'total_marks', name: 'total_marks', label: 'Total Marks', type: 'number', value: 100 },
            { id: 'duration_minutes', name: 'duration_minutes', label: 'Duration (Minutes)', type: 'number', value: 60 },
            { id: 'start_date', name: 'start_date', label: 'Start Date & Time', type: 'datetime-local' },
            { id: 'end_date', name: 'end_date', label: 'End Date & Time', type: 'datetime-local' },
            {
                id: 'is_published', name: 'is_published', label: 'Status', type: 'select',
                options: [
                    { value: 'true', label: 'Published' },
                    { value: 'false', label: 'Draft / Hidden' }
                ]
            },
            { id: 'description', name: 'description', label: 'Instructions', type: 'textarea' }
        ];

        const formHtml = createForm(fields, 'Create Quiz', 'addQuizForm');
        showModal('Create New Quiz', formHtml);

        const form = document.getElementById('addQuizForm');
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            try {
                API.showLoading();
                await QuizAPI.createQuiz(data);
                showToast('Quiz created successfully', 'success');
                closeModal();
                initQuiz();
            } catch (err) {
                showToast(err.message, 'error');
            } finally {
                API.hideLoading();
            }
        });
    } catch (err) {
        API.hideLoading();
        showToast('Error loading details: ' + err.message, 'error');
    }
}

async function editQuiz(index) {
    const quiz = window.allQuizzes[index];
    if (!quiz) return;

    const fields = [
        { id: 'title', name: 'title', label: 'Quiz Title', required: true, value: quiz.title },
        {
            id: 'quiz_type', name: 'quiz_type', label: 'Quiz Type', type: 'select', value: quiz.quiz_type,
            options: [
                { value: 'practice', label: 'Practice Quiz' },
                { value: 'graded', label: 'Graded Quiz' },
                { value: 'assignment', label: 'Assignment' },
                { value: 'mock_test', label: 'Mock Test' }
            ]
        },
        {
            id: 'difficulty_level', name: 'difficulty_level', label: 'Difficulty', type: 'select', value: quiz.difficulty_level,
            options: [
                { value: 'easy', label: 'Easy' },
                { value: 'medium', label: 'Medium' },
                { value: 'hard', label: 'Hard' }
            ]
        },
        { id: 'total_questions', name: 'total_questions', label: 'Number of Questions', type: 'number', value: quiz.total_questions },
        { id: 'duration_minutes', name: 'duration_minutes', label: 'Duration (Minutes)', type: 'number', value: quiz.duration_minutes },
        {
            id: 'is_published', name: 'is_published', label: 'Status', type: 'select', value: quiz.is_published ? 'true' : 'false',
            options: [
                { value: 'true', label: 'Published' },
                { value: 'false', label: 'Draft / Hidden' }
            ]
        }
    ];

    const formHtml = createForm(fields, 'Update Quiz', 'editQuizForm');
    showModal(`Edit Quiz: ${quiz.title}`, formHtml);

    const form = document.getElementById('editQuizForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            API.showLoading();
            await QuizAPI.updateQuiz(quiz.id, data);
            showToast('Quiz updated successfully', 'success');
            closeModal();
            initQuiz();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });
}

async function deleteQuiz(index) {
    const quiz = window.allQuizzes[index];
    if (!quiz) return;

    const confirmed = await showConfirmDialog(`Are you sure you want to delete "${quiz.title}"?`);
    if (!confirmed) return;

    try {
        API.showLoading();
        await QuizAPI.deleteQuiz(quiz.id);
        showToast('Quiz deleted successfully', 'success');
        initQuiz();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        API.hideLoading();
    }
}

async function attemptQuiz(index) {
    const quiz = window.allQuizzes[index];
    if (!quiz) return;

    const content = `
        <div class="empty-state" style="padding:32px 0;">
            <div class="empty-icon" style="font-size:56px;">📝</div>
            <div class="empty-title" style="margin-top:16px;">${escapeHtml(quiz.title)}</div>
            <div class="empty-message" style="margin-top:8px;">
                <strong>${quiz.total_questions || 0}</strong> questions &nbsp;·&nbsp;
                <strong>${quiz.duration_minutes || '—'}</strong> min &nbsp;·&nbsp;
                <strong>${quiz.total_marks || 0}</strong> marks
            </div>
            <p class="text-muted" style="margin-top:16px; font-size:14px;">
                Online quiz attempt is coming soon. Please contact your teacher to take this quiz.
            </p>
        </div>
    `;
    showModal('Quiz Details', content);
}
