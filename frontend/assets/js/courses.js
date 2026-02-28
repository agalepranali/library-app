// ============================================
// COURSES MODULE
// ============================================

async function initCourses() {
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

        coursesContent.innerHTML = html;

    } catch (err) {
        error('Courses loading error:', err);
        coursesContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}

function viewCourseDetail(courseId) {
    log('Viewing course:', courseId);
    showToast('Course details coming soon!', 'info');
}
