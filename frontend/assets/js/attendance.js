// ============================================
// ATTENDANCE MODULE
// ============================================

async function initAttendance() {
    const attendanceContent = document.getElementById('attendanceContent');
    attendanceContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        const attendance = await StudentAPI.getAttendance();

        if (!attendance || attendance.length === 0) {
            attendanceContent.innerHTML = createEmptyState(
                '📝',
                'No Attendance Records',
                'Your attendance records will appear here.'
            );
            return;
        }

        // Calculate statistics
        const totalClasses = attendance.length;
        const presentCount = attendance.filter(a => a.status === 'present').length;
        const attendancePercent = ((presentCount / totalClasses) * 100).toFixed(1);

        let html = '<div class="attendance-stats">';
        html += createStatCard('Total Classes', totalClasses, 'primary');
        html += createStatCard('Present', presentCount, 'success');
        html += createStatCard('Attendance %', attendancePercent + '%',
            attendancePercent >= 75 ? 'success' : 'danger');
        html += '</div>';

        // Attendance Table
        html += '<h3>Attendance Records</h3>';
        html += createTable(
            ['Date', 'Subject', 'Status', 'Notes'],
            attendance.map(a => [
                formatDate(a.date),
                a.subject,
                getStatusBadge(a.status),
                a.notes || '-'
            ])
        );

        attendanceContent.innerHTML = html;

    } catch (err) {
        error('Attendance loading error:', err);
        attendanceContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}
