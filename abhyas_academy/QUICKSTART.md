"""
Quick start guide and configuration checklist
"""

# ABHYAS ACADEMY - QUICK START GUIDE

## Pre-Installation Checklist
- [ ] Python 3.9+ installed
- [ ] MySQL Server installed (optional for development)
- [ ] pip updated
- [ ] Git installed

## Installation Steps (Windows)
1. Extract the project folder
2. Double-click setup.bat
3. Follow the prompts to create superuser
4. Done!

## Installation Steps (Linux/macOS)
1. Extract the project folder
2. Run: chmod +x setup.sh
3. Run: ./setup.sh
4. Follow the prompts to create superuser
5. Done!

## First-Time Setup
1. Access http://localhost:8000/admin/
2. Login with superuser credentials
3. Go to "Academy Settings" and update academy information
4. Create courses in "Academics" > "Courses"
5. Create subjects for each course
6. Add facility information in "Library" > "Library Facilities"

## Sample Data Creation
Run these commands to create sample data:

```bash
python manage.py shell
```

Then in Python shell:
```python
from apps.academics.models import Course, Subject
from django.contrib.auth import get_user_model

User = get_user_model()

# Create a course
course = Course.objects.create(
    code="12-ENG",
    name="Class 12 - English Medium",
    level="12th",
    medium="english",
    annual_fee=50000,
    total_seats=50
)

# Create subject
subject = Subject.objects.create(
    code="MTH-001",
    name="Mathematics",
    course=course,
    total_marks=100,
    passing_marks=40
)

print("Sample data created successfully!")
```

## Configuration Files
- .env - Environment variables (copy from .env.example)
- settings.py - Django settings
- urls.py - URL routing

## Troubleshooting

### Issue: Database error
Solution: Run `python manage.py migrate`

### Issue: Static files not loading
Solution: Run `python manage.py collectstatic --noinput`

### Issue: Email not sending
Solution: Check .env EMAIL configuration

### Issue: Port 8000 already in use
Solution: Run `python manage.py runserver 8001`

## Testing Credentials
After setup, you can login at http://localhost:8000/login/

## Important Directories
- /media/ - User uploads (documents, images)
- /staticfiles/ - Collected static files (production)
- /logs/ - Application logs

## Next Steps
1. Configure email settings for notifications
2. Set up Razorpay test keys for payments
3. Create courses and faculty
4. Upload library books
5. Create admission slots

## Support
For issues, check the README.md file or contact support.

## Security Reminders
- Change SECRET_KEY in production
- Set DEBUG=False in production
- Use environment variables for sensitive data
- Enable HTTPS in production
- Regularly update dependencies
- Review ALLOWED_HOSTS configuration
