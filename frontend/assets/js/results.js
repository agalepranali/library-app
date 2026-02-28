// ============================================
// RESULTS MODULE
// ============================================

async function initResults() {
    const resultsContent = document.getElementById('resultsContent');
    resultsContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        const results = await StudentAPI.getResults() || [];

        if (!results || results.length === 0) {
            resultsContent.innerHTML = createEmptyState(
                '📊',
                'No Results Yet',
                'Your test results will appear here.'
            );
            return;
        }

        // Calculate overall performance
        const totalMarks = results.reduce((sum, r) => sum + parseFloat(r.total_marks), 0);
        const obtainedMarks = results.reduce((sum, r) => sum + parseFloat(r.obtained_marks), 0);
        const overallPercentage = ((obtainedMarks / totalMarks) * 100).toFixed(1);

        let html = '<div class="dashboard-grid">';
        html += createStatCard('Total Tests', results.length, 'primary');
        html += createStatCard('Overall %', overallPercentage + '%', 'success');
        html += createStatCard('Total Marks', Math.round(obtainedMarks) + '/' + Math.round(totalMarks), 'info');
        html += '</div>';

        // Results Table
        html += '<h3>Test Results</h3>';
        html += createTable(
            ['Subject', 'Test Type', 'Marks', 'Grade', 'Date', 'Remarks'],
            results.map(r => [
                r.subject, // fixed property name
                r.test_type,
                `${r.obtained_marks}/${r.total_marks}`,
                `<span style="color: ${getGradeColor(r.grade)}; font-weight: bold;">${r.grade}</span>`,
                formatDate(r.test_date),
                r.remarks || '-'
            ])
        );

        resultsContent.innerHTML = html;

    } catch (err) {
        error('Results loading error:', err);
        resultsContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}
