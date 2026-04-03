"""
URL Configuration for Abhyas Academy project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.core.views import HomeView, ClassesView, LibraryView

# ── REST API imports ─────────────────────────────────────────────────────────
from apps.accounts.api_views import (
    LoginAPIView, LogoutAPIView, UserProfileAPIView, UserListAPIView, UserDetailAPIView
)
from apps.academics.api_views import (
    CourseListAPIView, CourseDetailAPIView, CourseSubjectsAPIView,
    AttendanceListAPIView, StudentAttendanceAPIView,
    ResultListAPIView, StudentResultsAPIView, StudentListAPIView,
    SyllabusListAPIView, SyllabusDetailAPIView, NoteListAPIView, NoteDetailAPIView,
    SubjectListAPIView,
)
from apps.admission.api_views import AdmissionListAPIView, AdmissionDetailAPIView
from apps.library.api_views import (
    BookListAPIView, BookDetailAPIView, BookIssueAPIView,
    BookReturnAPIView, MyBooksAPIView,
)
from apps.payment.api_views import (
    PaymentListAPIView, PaymentDetailAPIView,
    PaymentInitiateAPIView, PaymentVerifyAPIView, PaymentUpdateAPIView
)
from apps.quiz.api_views import QuizListAPIView, QuizDetailAPIView
from apps.core.api_views import GalleryListAPIView, GalleryDetailAPIView

# ── API URL patterns ──────────────────────────────────────────────────────────
api_urlpatterns = [
    # Auth
    path('auth/login/',  LoginAPIView.as_view(),  name='api_login'),
    path('auth/logout/', LogoutAPIView.as_view(), name='api_logout'),

    # Users
    path('users/',         UserListAPIView.as_view(),    name='api_user_list'),
    path('users/profile/', UserProfileAPIView.as_view(), name='api_user_profile'),
    path('users/<str:user_id>/', UserDetailAPIView.as_view(), name='api_user_detail'),

    # Students
    path('students/', StudentListAPIView.as_view(), name='api_student_list'),

    # Courses
    path('courses/',                          CourseListAPIView.as_view(),     name='api_course_list'),
    path('courses/<str:course_id>/',          CourseDetailAPIView.as_view(),   name='api_course_detail'),
    path('courses/<str:course_id>/subjects/', CourseSubjectsAPIView.as_view(), name='api_course_subjects'),

    # Attendance
    path('attendance/',         AttendanceListAPIView.as_view(),   name='api_attendance_list'),
    path('attendance/student/', StudentAttendanceAPIView.as_view(), name='api_attendance_student'),
    path('subjects/', SubjectListAPIView.as_view(), name='api_subject_list'),
    # note: course subjects already added above earlier in this list
    # path('courses/<str:course_id>/subjects/', CourseSubjectsAPIView.as_view(), name='api_course_subjects'),

    # Results
    path('results/',         ResultListAPIView.as_view(),   name='api_result_list'),
    path('results/student/', StudentResultsAPIView.as_view(), name='api_result_student'),

    # Syllabi
    path('academics/syllabi/', SyllabusListAPIView.as_view(), name='api_syllabus_list'),
    path('academics/syllabi/<str:syllabus_id>/', SyllabusDetailAPIView.as_view(), name='api_syllabus_detail'),

    # Notes
    path('academics/notes/', NoteListAPIView.as_view(), name='api_note_list'),
    path('academics/notes/<str:note_id>/', NoteDetailAPIView.as_view(), name='api_note_detail'),

    # Quiz
    path('quiz/', QuizListAPIView.as_view(), name='api_quiz_list'),
    path('quiz/<str:quiz_id>/', QuizDetailAPIView.as_view(), name='api_quiz_detail'),

    # Admission
    path('admission/',             AdmissionListAPIView.as_view(),            name='api_admission_list'),
    path('admission/<str:admission_id>/', AdmissionDetailAPIView.as_view(),   name='api_admission_detail'),

    # Library
    path('library/books/',                         BookListAPIView.as_view(),   name='api_book_list'),
    path('library/books/<str:book_id>/',           BookDetailAPIView.as_view(), name='api_book_detail'),
    path('library/books/<str:book_id>/issue/',     BookIssueAPIView.as_view(),  name='api_book_issue'),
    path('library/books/<str:book_id>/return/',    BookReturnAPIView.as_view(), name='api_book_return'),
    path('library/my-books/',                      MyBooksAPIView.as_view(),    name='api_my_books'),

    # Payments
    path('payments/',          PaymentListAPIView.as_view(),    name='api_payment_list'),
    path('payments/initiate/', PaymentInitiateAPIView.as_view(), name='api_payment_initiate'),
    path('payments/verify/',   PaymentVerifyAPIView.as_view(),  name='api_payment_verify'),
    path('payments/<str:payment_id>/update/', PaymentUpdateAPIView.as_view(), name='api_payment_update'),
    path('payments/<str:payment_id>/', PaymentDetailAPIView.as_view(), name='api_payment_detail'),

    # Gallery
    path('gallery/', GalleryListAPIView.as_view(), name='api_gallery_list'),
    path('gallery/<str:item_id>/', GalleryDetailAPIView.as_view(), name='api_gallery_detail'),
]

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # ── REST API ──────────────────────────────────────────────────────────────
    path('api/', include(api_urlpatterns)),

    # Core/Home URLs
    path('', HomeView.as_view(), name='home'),
    path('classes/', ClassesView.as_view(), name='classes'),
    path('library-info/', LibraryView.as_view(), name='library_info'),

    # Accounts (Authentication - template-based)
    path('accounts/', include('apps.accounts.urls')),

    # Admission
    path('admission/', include('apps.admission.urls')),

    # Academics
    path('academics/', include('apps.academics.urls')),

    # Library
    path('library/', include('apps.library.urls')),

    # Quiz
    path('quiz/', include('apps.quiz.urls')),

    # Payment
    path('payment/', include('apps.payment.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Admin customization
admin.site.site_header = "Abhyas Academy Admin"
admin.site.site_title = "Admin Portal"
admin.site.index_title = "Welcome to Abhyas Academy Administration"
