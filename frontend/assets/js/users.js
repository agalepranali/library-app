// ============================================
// USER MANAGEMENT MODULE
// ============================================

let allUsers = [];
let userSearchQuery = '';

async function initUsers() {
    const user = Auth.getCurrentUser();
    if (user.role !== 'admin') {
        await navigateToPage('dashboard');
        return;
    }

    log('Loading User Management...');
    const usersContent = document.getElementById('usersContent');
    usersContent.innerHTML = '<div class="loading-spinner active" style="position:static; background:none;"><div class="spinner" style="border-top-color:var(--primary-color)"></div></div>';

    try {
        allUsers = await AdminAPI.getUsers();
        renderUserDashboard();
        setupUserSearch();
    } catch (err) {
        error('Failed to load users:', err);
        usersContent.innerHTML = createEmptyState('⚠️', 'Error', 'Failed to load user list.');
    }
}

function renderUserDashboard() {
    const usersContent = document.getElementById('usersContent');
    const overview = document.getElementById('adminDashboardOverview');

    // 1. Update Overview Stats
    const stats = {
        total: allUsers.length,
        active: allUsers.filter(u => u.is_active).length,
        inactive: allUsers.filter(u => !u.is_active).length,
        new: allUsers.filter(u => {
            const joined = new Date(u.date_joined);
            const sevenDaysAgo = new Date();
            sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
            return joined > sevenDaysAgo;
        }).length
    };

    overview.style.display = 'grid';
    overview.style.gridTemplateColumns = 'repeat(auto-fit, minmax(150px, 1fr))';
    overview.style.gap = '15px';
    overview.innerHTML = `
        ${createStatCard('Total Users', stats.total, 'primary')}
        ${createStatCard('Active', stats.active, 'success')}
        ${createStatCard('Inactive/Banned', stats.inactive, 'danger')}
        ${createStatCard('New (7d)', stats.new, 'info')}
    `;

    // 2. Filter and Render Table
    updateUserTable();
}

function setupUserSearch() {
    const searchInput = document.getElementById('userListSearch');
    if (searchInput) {
        searchInput.addEventListener('input', debounce((e) => {
            userSearchQuery = e.target.value.toLowerCase();
            updateUserTable();
        }, 300));
    }
}

function updateUserTable() {
    const usersContent = document.getElementById('usersContent');

    const filteredUsers = allUsers.filter(user => {
        const name = `${user.first_name} ${user.last_name} ${user.username}`.toLowerCase();
        const email = (user.email || '').toLowerCase();
        return name.includes(userSearchQuery) || email.includes(userSearchQuery);
    });

    if (filteredUsers.length === 0) {
        usersContent.innerHTML = createEmptyState('🔍', 'No users found', 'Try a different search term.');
        return;
    }

    // Store globally for action handlers
    window.currentFilteredUsers = filteredUsers;

    const headers = ['Name', 'Username', 'Email', 'Role', 'Status', 'Joined'];
    const rows = filteredUsers.map(user => [
        `<strong>${escapeHtml((user.first_name + ' ' + user.last_name).trim() || user.username)}</strong>`,
        `<code style="font-size:12px;">${escapeHtml(user.username)}</code>`,
        escapeHtml(user.email || 'N/A'),
        `<span class="user-role">${user.role.toUpperCase()}</span>`,
        user.is_active ? getStatusBadge('active') : getStatusBadge('inactive'),
        formatDate(user.date_joined)
    ]);

    const actions = [
        { type: 'edit', label: 'Edit User', onClick: 'editUser' },
        { type: 'delete', label: 'Delete User', onClick: 'deleteUserByIndex' }
    ];

    usersContent.innerHTML = createDataTable(headers, rows, actions);
}

// Wrapper for delete using index
async function deleteUserByIndex(index) {
    const user = window.currentFilteredUsers ? window.currentFilteredUsers[index] : allUsers[index];
    if (!user) return;

    if (!confirm(`Are you sure you want to delete user: ${user.username}?`)) return;

    try {
        API.showLoading();
        await AdminAPI.deleteUser(user.id);
        showToast('User deleted successfully', 'success');
        await initUsers();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        API.hideLoading();
    }
}

// ── ACTIONS ──────────────────────────────────────────────────────────────────

async function toggleUserStatus(userId, currentStatus) {
    const action = currentStatus ? 'suspend' : 'activate';
    if (!confirm(`Are you sure you want to ${action} this user?`)) return;

    try {
        await AdminAPI.updateUser(userId, { is_active: !currentStatus });
        showToast(`User ${action}ed successfully`, 'success');

        // Refresh local data
        const user = allUsers.find(u => u.id === userId);
        if (user) user.is_active = !currentStatus;
        updateUserTable();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function deleteUser(userId) {
    if (!confirm('Are you sure you want to PERMANENTLY delete this user? This cannot be undone.')) return;

    try {
        await AdminAPI.deleteUser(userId);
        showToast('User deleted successfully', 'success');

        // Remove from local list
        allUsers = allUsers.filter(u => u.id !== userId);
        renderUserDashboard();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function editUser(index) {
    const user = window.currentFilteredUsers ? window.currentFilteredUsers[index] : allUsers[index];
    if (!user) return;

    const fields = [
        { id: 'username', name: 'username', label: 'Username', required: true, value: user.username },
        { id: 'email', name: 'email', label: 'Email Address', type: 'email', required: true, value: user.email },
        { id: 'first_name', name: 'first_name', label: 'First Name', required: true, value: user.first_name },
        { id: 'last_name', name: 'last_name', label: 'Last Name', required: true, value: user.last_name },
        {
            id: 'role', name: 'role', label: 'User Role', type: 'select', required: true, value: user.role,
            options: [
                { value: 'student', label: 'Student' },
                { value: 'teacher', label: 'Faculty / Teacher' },
                { value: 'accountant', label: 'Accountant' },
                { value: 'librarian', label: 'Librarian' },
                { value: 'admin', label: 'Administrator' }
            ]
        },
        {
            id: 'password', name: 'password', label: 'New Password',
            type: 'password', placeholder: 'Leave blank to keep current password',
            value: ''
        },
        {
            id: 'confirm_password', name: 'confirm_password', label: 'Confirm New Password',
            type: 'password', placeholder: 'Repeat new password',
            value: ''
        },
        {
            id: 'qualification', name: 'qualification', label: 'Qualification',
            conditional: { field: 'role', value: 'teacher' },
            value: user.qualification || ''
        },
        {
            id: 'experience', name: 'experience', label: 'Experience (Years)', type: 'number',
            conditional: { field: 'role', value: 'teacher' },
            value: user.experience || ''
        },
        {
            id: 'specialization', name: 'specialization', label: 'Specialization',
            conditional: { field: 'role', value: 'teacher' },
            value: user.specialization || ''
        }
    ];

    const formHtml = createForm(fields, 'Update User', 'editUserForm');
    showModal(`Edit User: ${user.username}`, formHtml);

    // Setup form submit
    const form = document.getElementById('editUserForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const userData = Object.fromEntries(formData.entries());

        // Validate password fields
        const newPassword = userData.password || '';
        const confirmPassword = userData.confirm_password || '';
        delete userData.confirm_password;

        if (newPassword) {
            if (newPassword.length < 6) {
                showToast('Password must be at least 6 characters.', 'error');
                return;
            }
            if (newPassword !== confirmPassword) {
                showToast('Passwords do not match.', 'error');
                return;
            }
        } else {
            delete userData.password; // don't send empty password
        }

        try {
            API.showLoading();
            await AdminAPI.updateUser(user.id, userData);
            showToast('User updated successfully', 'success');
            closeModal();
            await initUsers();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });

    // Manually trigger conditional fields check
    const roleSelect = document.getElementById('role');
    if (roleSelect) handleFormConditionalFields(roleSelect);
}

function showAddUserModal() {
    const fields = [
        { id: 'username', name: 'username', label: 'Username', required: true, placeholder: 'e.g. johndoe' },
        { id: 'email', name: 'email', label: 'Email Address', type: 'email', required: true, placeholder: 'e.g. john@example.com' },
        { id: 'password', name: 'password', label: 'Password', type: 'password', required: true, placeholder: 'Minimum 6 characters' },
        { id: 'first_name', name: 'first_name', label: 'First Name', required: true },
        { id: 'last_name', name: 'last_name', label: 'Last Name', required: true },
        {
            id: 'role', name: 'role', label: 'User Role', type: 'select', required: true,
            options: [
                { value: 'student', label: 'Student' },
                { value: 'teacher', label: 'Faculty / Teacher' },
                { value: 'accountant', label: 'Accountant' },
                { value: 'librarian', label: 'Librarian' },
                { value: 'admin', label: 'Administrator' }
            ]
        },
        // Conditional Faculty Fields
        {
            id: 'qualification', name: 'qualification', label: 'Qualification',
            conditional: { field: 'role', value: 'teacher' },
            placeholder: 'e.g. PhD in Mathematics'
        },
        {
            id: 'experience', name: 'experience', label: 'Experience (Years)', type: 'number',
            conditional: { field: 'role', value: 'teacher' },
            placeholder: 'e.g. 5'
        },
        {
            id: 'specialization', name: 'specialization', label: 'Specialization',
            conditional: { field: 'role', value: 'teacher' },
            placeholder: 'e.g. Algebra, Calculus'
        }
    ];

    const formHtml = createForm(fields, 'Create User', 'addUserForm');
    showModal('Add New User', formHtml);

    // Setup form submit
    const form = document.getElementById('addUserForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const userData = Object.fromEntries(formData.entries());

        try {
            API.showLoading();
            const response = await AdminAPI.createUser(userData);
            showToast(response.message || 'User created successfully', 'success');
            closeModal();
            await initUsers();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });

    // Manually trigger conditional fields check in case default role has conditions
    const roleSelect = document.getElementById('role');
    if (roleSelect) handleFormConditionalFields(roleSelect);
}
