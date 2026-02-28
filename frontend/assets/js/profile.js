// ============================================
// PROFILE MODULE
// ============================================

async function initProfile() {
    const profileContent = document.getElementById('profileContent');
    profileContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        const user = Auth.getCurrentUser();
        const profile = await AuthAPI.getProfile().catch(() => user);

        let html = '<div class="profile-container">';

        // Profile Card
        html += `
            <div class="profile-card">
                <div class="profile-avatar">👤</div>
                <div class="profile-name">${escapeHtml(profile.first_name)} ${escapeHtml(profile.last_name)}</div>
                <div class="profile-role">${getRoleDisplayText(profile.role)}</div>
            </div>

            <div class="profile-info">
                <div class="info-row">
                    <div class="info-label">Email:</div>
                    <div class="info-value">${escapeHtml(profile.email)}</div>
                </div>
                <div class="info-row">
                    <div class="info-label">Username:</div>
                    <div class="info-value">${escapeHtml(profile.username)}</div>
                </div>
                <div class="info-row">
                    <div class="info-label">Phone:</div>
                    <div class="info-value">${escapeHtml(profile.phone || 'Not provided')}</div>
                </div>
                <div class="info-row">
                    <div class="info-label">Date of Birth:</div>
                    <div class="info-value">${profile.date_of_birth ? formatDate(profile.date_of_birth) : 'Not provided'}</div>
                </div>
                <div class="info-row">
                    <div class="info-label">Gender:</div>
                    <div class="info-value">${escapeHtml(profile.gender || 'Not specified')}</div>
                </div>
                <div class="info-row">
                    <div class="info-label">Address:</div>
                    <div class="info-value">${escapeHtml(profile.address || 'Not provided')}</div>
                </div>
                <div class="info-row">
                    <div class="info-label">City:</div>
                    <div class="info-value">${escapeHtml(profile.city || 'Not provided')}</div>
                </div>
                <div class="info-row">
                    <div class="info-label">State:</div>
                    <div class="info-value">${escapeHtml(profile.state || 'Not provided')}</div>
                </div>
                <div class="info-row">
                    <div class="info-label">Member Since:</div>
                    <div class="info-value">${formatDate(profile.created_at)}</div>
                </div>
            </div>
        </div>`;

        profileContent.innerHTML = html;

    } catch (err) {
        error('Profile loading error:', err);
        profileContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}
