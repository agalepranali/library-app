# Abhyas Academy - Educational & Library Management System

A complete full-stack Django web application for managing student admissions, courses, faculty, fees, library resources, quizzes, attendance, and academic performance with role-based dashboards.

## 🎯 Overview

Abhyas Academy is a comprehensive educational management platform that streamlines:
- **Student Admissions** - Online admission with automatic ID generation and Excel export
- **Library Management** - Book tracking, digital resources, and seat availability
- **Academic Management** - Courses, timetables, attendance, and performance tracking
- **Quiz & Assessments** - Timer-based quizzes with instant results and leaderboards
- **Payment Processing** - Razorpay integration for secure online payments
- **Role-based Access** - Separate dashboards for Admin, Teachers, Students, and Parents

## 📋 Features

### 1. **Admission Module**
- ✅ Online admission form with 2-day free trial option
- ✅ Auto-generation of Student ID (ABY2026XXX format)
- ✅ Auto-generation of Login ID and Password
- ✅ Document upload (Birth Certificate, Marksheet, etc.)
- ✅ Automatic Excel export (CSV/XLSX)
- ✅ Email confirmation and payment redirect
- ✅ PDF receipt generation

### 2. **Library Management**
- ✅ Book catalog with search by subject, author, code
- ✅ Book issue and return tracking
- ✅ Due date reminders with fine calculation
- ✅ Digital resources (PDFs, videos)
- ✅ Live seat availability counter
- ✅ Library membership management
- ✅ Overdue notifications

### 3. **Academic Management**
- ✅ Courses (6th-12th, entrance coaching) in English/Hindi medium
- ✅ Faculty profiles with qualifications and experience
- ✅ Subject management per course
- ✅ Timetable scheduling
- ✅ Attendance tracking (Present/Absent/Leave/Late)
- ✅ Test results management with grading
- ✅ Notes and syllabus upload
- ✅ Fee structure with installment options

### 4. **Quiz & Tests**
- ✅ Subject-wise quizzes with difficulty levels
- ✅ Timer-based attempts (MCQ, True/False, Fill blanks)
- ✅ Instant results with explanations
- ✅ Negative marking support
- ✅ Weekly/Monthly/All-time leaderboards
- ✅ Question bank system
- ✅ Quiz performance analytics

### 5. **Payment Integration**
- ✅ Razorpay payment gateway (Test Mode)
- ✅ Admission fee and course fee payments
- ✅ Installment payment tracking
- ✅ Payment reminders via email
- ✅ Receipt generation and download
- ✅ Refund processing

### 6. **Role-based Dashboards**
- ✅ **Admin**: Admission management, faculty/student management, reports, analytics
- ✅ **Teacher**: Upload notes, mark attendance, upload results, create quizzes
- ✅ **Student**: View attendance, class timetable, test results, download notes, payment history
- ✅ **Parent**: View child's attendance, performance, payment history

### 7. **Notifications**
- ✅ Admission confirmation emails
- ✅ Fee reminders
- ✅ Result updates
- ✅ Event notifications
- ✅ In-app notifications

## 🧱 Tech Stack

**Frontend:**
- HTML5
- CSS3
- Bootstrap 5
- JavaScript

**Backend:**
- Python 3.9+
- Django 4.2
- Django REST Framework

**Database:**
- MySQL (recommended) or SQLite

**Payment Gateway:**
- Razorpay (Test Mode)

**Additional Libraries:**
- Pandas (Excel export)
- OpenPyXL (Excel files)
- ReportLab (PDF generation)
- Pillow (Image handling)

## 📁 Project Structure

```
abhyas_academy/
├── abhyas_academy/          # Project config
│   ├── settings.py          # Django settings
│   ├── urls.py              # URL routing
│   └── wsgi.py              # WSGI config
├── apps/                    # Django apps
│   ├── accounts/            # Authentication
│   ├── admission/           # Student admission
│   ├── academics/           # Courses, faculty, attendance
│   ├── library/             # Library management
│   ├── quiz/                # Quiz system
│   ├── payment/             # Payment processing
│   └── core/                # Home, general settings
├── templates/               # HTML templates
│   ├── base/                # Base templates
│   ├── home/                # Home page
│   ├── accounts/            # Auth templates
│   ├── admission/           # Admission templates
│   ├── dashboard/           # Dashboard templates
│   ├── library/             # Library templates
│   ├── academics/           # Academics templates
│   └── quiz/                # Quiz templates
├── static/                  # Static files
│   ├── css/                 # Stylesheets
│   ├── js/                  # JavaScript
│   └── images/              # Images
├── utils/                   # Utility functions
│   ├── helpers.py           # Helper functions
│   ├── payment.py           # Razorpay integration
│   └── __init__.py
├── media/                   # User uploads
├── manage.py                # Django management
└── requirements.txt         # Python dependencies
```

## 🚀 Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- MySQL Server (optional, SQLite can be used for development)

### Step 1: Clone the Repository
```bash
cd abhyas_academy
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create a `.env` file in the project root:

```env
# Django
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_ENGINE=django.db.backends.mysql
DB_NAME=abhyas_academy
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Razorpay
RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret
```

### Step 5: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Create Superuser
```bash
python manage.py createsuperuser
```

### Step 7: Collect Static Files (Production)
```bash
python manage.py collectstatic --noinput
```

### Step 8: Run Development Server
```bash
python manage.py runserver
```

Visit `http://localhost:8000` to access the application.

## 📊 Database Models

### Core Models
- **User** - Custom user model with roles (Student, Teacher, Parent, Admin)
- **Course** - Academic courses and classes
- **Subject** - Individual subjects in courses
- **Faculty** - Teacher information
- **Admission** - Student admission records
- **Payment** - Payment tracking
- **Attendance** - Student attendance
- **TestResult** - Test scores and grades
- **LibraryBook** - Book catalog
- **BookIssue** - Book borrowing tracking
- **Quiz** - Quiz templates
- **QuizAttempt** - Student quiz attempts
- **Announcement** - Academy announcements

All models include proper relationships (ForeignKey, M2M), timestamps, and audit trails.

## 🔐 Security Features

- ✅ Role-based access control (RBAC)
- ✅ Password hashing (Django built-in)
- ✅ Session-based authentication
- ✅ CSRF protection
- ✅ SQL injection prevention
- ✅ XSS protection
- ✅ Secure file uploads
- ✅ Audit logging
- ✅ Two-factor authentication ready

## 📝 API Endpoints (REST Framework Ready)

```
/api/
├── courses/
├── subjects/
├── attendance/
├── test-results/
├── quiz/
└── payments/
```

## 🧪 Testing

Run tests with:
```bash
python manage.py test
```

## 📈 Future Enhancements

- [ ] AI-based performance analytics
- [ ] QR code attendance
- [ ] Digital ID card generation
- [ ] Certificate auto-generation (PDF)
- [ ] Multi-language support (Hindi/English)
- [ ] Mobile app REST API
- [ ] Real-time notifications (WebSockets)
- [ ] Advanced reporting dashboard
- [ ] Video conferencing integration
- [ ] Blockchain certificates

## 🤝 Contributing

1. Create your feature branch (`git checkout -b feature/AmazingFeature`)
2. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
3. Push to the branch (`git push origin feature/AmazingFeature`)
4. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see LICENSE.txt file for details.

## 👨‍💼 Support

For issues, bugs, or feature requests, please create an issue in the repository or contact:
- Email: support@abhyasacademy.com
- Phone: +91 9876543210

## 📚 Documentation

Detailed documentation is available in the `/docs` folder including:
- Database schema diagram
- API documentation
- User manual
- Admin guide
- Deployment guide

## 🎓 Sample Login Credentials

After setting up:
```
Username: admin
Password: (Set during createsuperuser)

Admin Panel: http://localhost:8000/admin/
```

## ✨ Features Highlights

### Admission Module Output Example:
```
Student Admitted Successfully!
Student ID: ABY2026001
Login ID: rahul123
Password: Pass4589
Email Confirmation Sent to: rahul@example.com
Payment Link: http://localhost:8000/payment/gateway/payment-id/
```

### Performance Analytics:
- Total Tests: 15
- Average Score: 78.5%
- Highest Score: 95%
- Lowest Score: 62%
- Attendance: 92%

## 🌐 Deployment

For production deployment:
1. Create a production `.env` file
2. Set `DEBUG=False`
3. Configure allowed hosts
4. Use a production database (MySQL/PostgreSQL)
5. Use a production web server (Gunicorn/uWSGI with Nginx)
6. Enable HTTPS
7. Configure proper logging

See `/docs/deployment.md` for detailed steps.

---

**Made with ❤️ by Abhyas Academy Development Team**

Version: 1.0.0
Last Updated: February 2026
