# Frontend Setup & Troubleshooting Guide

## Quick Start

### Option 1: Using Python Server (Recommended)

```bash
# Navigate to frontend directory
cd c:\Users\wakode\Desktop\library\ class\ aap\frontend

# Start server
python server.py

# Open browser
http://localhost:8080
```

### Option 2: Using Live Server (VS Code)

1. Install "Live Server" extension in VS Code
2. Right-click on `index.html`
3. Select "Open with Live Server"
4. Browser opens automatically

### Option 3: Using Node http-server

```bash
# Install globally (one time)
npm install -g http-server

# Navigate to frontend
cd frontend

# Start server
http-server -p 8080

# Open browser
http://localhost:8080
```

### Option 4: Direct File Open

Simply open `index.html` in browser:
```
file:///c:/Users/wakode/Desktop/library class aap/frontend/index.html
```

## Verify Setup

### 1. Check Backend is Running
```bash
# In project directory
cd c:\Users\wakode\Desktop\library\ class\ aap\abhyas_academy
python manage.py runserver

# Should show:
# Starting development server at http://127.0.0.1:8000/
```

### 2. Check Frontend Server
Open terminal and verify:
```
http://localhost:8080 → Frontend loaded
http://127.0.0.1:8000 → Django API available
```

### 3. Browser Developer Tools
Press `F12` to open DevTools:
- **Console tab**: Check for errors
- **Network tab**: Monitor API calls
- **Application tab**: Check local storage

## Configuration

### API Endpoint

Edit `frontend/assets/js/config.js`:

```javascript
// For local development
CONFIG.API_BASE_URL = 'http://127.0.0.1:8000/api'

// For production
CONFIG.API_BASE_URL = 'https://api.examplecom/api'
```

### Django CORS Settings

Edit `abhyas_academy/settings.py`:

```python
INSTALLED_APPS = [
    ...
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    ...
]

CORS_ALLOWED_ORIGINS = [
    'http://localhost:8080',
    'http://127.0.0.1:8080',
    'http://localhost:3000',
]
```

### Create Django API Endpoints

You may need to create API endpoints in Django:

```python
# abhyas_academy/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('apps.api.urls')),  # Add API URLs
]
```

Create `apps/api/urls.py`:

```python
from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    
    # Users
    path('users/profile/', views.ProfileView.as_view(), name='profile'),
    
    # Courses
    path('courses/', views.CourseListView.as_view(), name='courses'),
    path('courses/<uuid:pk>/subjects/', views.CourseSubjectsView.as_view()),
    
    # Admission
    path('admission/', views.AdmissionView.as_view(), name='admission'),
    
    # Attendance
    path('attendance/', views.AttendanceView.as_view(), name='attendance'),
    path('attendance/student/', views.StudentAttendanceView.as_view()),
    
    # Results
    path('results/', views.ResultsView.as_view(), name='results'),
    path('results/student/', views.StudentResultsView.as_view()),
    
    # Library
    path('library/books/', views.BookListView.as_view(), name='books'),
    path('library/my-books/', views.MyBooksView.as_view()),
    
    # Payments
    path('payments/', views.PaymentsView.as_view(), name='payments'),
]
```

## Troubleshooting

### Problem: "Failed to fetch" or CORS Error

**Error Message:**
```
Access to XMLHttpRequest blocked by CORS policy
```

**Solution:**
1. Ensure Django CORS headers are configured
2. Add frontend URL to `CORS_ALLOWED_ORIGINS`
3. Restart Django server
4. Clear browser cache (Ctrl+Shift+Delete)

### Problem: Login Not Working

**Steps to Debug:**
1. Open DevTools (F12) → Network tab
2. Try logging in
3. Look for failed requests
4. Check response status and message

**Common Issues:**
- Wrong credentials
- API endpoint not available
- Token not saved

**Solution:**
```javascript
// In console, check user data
localStorage.getItem('auth_token');      // Should have token
localStorage.getItem('current_user');    // Should have user object
```

### Problem: Dashboard Not Loading

**Symptoms:**
- Blank dashboard
- Spinner spinning forever
- Console errors

**Debug Steps:**
```javascript
// In console:
Auth.getCurrentUser();  // Check current user
API.get('/courses/');   // Test API call directly

// Check network requests
// Look for failed API calls with status 401, 404, 500
```

**Solutions:**
1. Verify backend is running
2. Check API endpoints exist
3. Verify token is valid
4. Clear cache and reload

### Problem: API Returning 404

**Error:**
```
NotFound: [404] Not Found
```

**Solution:**
1. Verify endpoint URL in console
2. Check endpoint exists in Django
3. Verify API is created properly
4. Test with Postman or curl

```bash
# Test in terminal
curl http://127.0.0.1:8000/api/courses/ \
  -H "Authorization: Bearer {token}"
```

### Problem: Tokenexpired

**Error:**
```
Unauthorized: [401] Invalid token
```

**Solution:**
- Logout and login again
- Clear browser cache and local storage
- Check token expiration time

```javascript
// In console to clear:
localStorage.clear();
location.reload();
```

### Problem: Slow Performance

**First, identify bottleneck:**

```javascript
// In console:
performance.timing
performance.getEntriesByType("navigation")
performance.getEntriesByType("resource")
```

**Optimizations:**
1. Enable browser caching
2. Minify CSS/JS
3. Implement pagination
4. Reduce API calls

### Problem: Mobile Not Working

**Test responsive design:**
1. Open DevTools (F12)
2. Click device toolbar icon
3. Select mobile device
4. Test navigation

**Common Mobile Issues:**
- Sidebar not closing
- Menu items overlapping
- Touch events not working

**Fix:**
- Update responsive.css
- Test on actual device
- Use device emulation

## Advanced Debugging

### Check Network Requests

1. Open DevTools
2. Go to Network tab
3. Perform action
4. Review each request:
   - Status code
   - Headers
   - Response
   - Timing

### Check Application Storage

1. Open DevTools
2. Go to Application tab
3. Check Local Storage:
   - `auth_token` - JWT token
   - `current_user` - User data
4. Check Cookies (if any)

### Test API Directly

Using Python requests library:
```python
import requests

token = "your_jwt_token"
headers = {'Authorization': f'Bearer {token}'}

# Test endpoint
response = requests.get(
    'http://127.0.0.1:8000/api/courses/',
    headers=headers
)

print(response.status_code)
print(response.json())
```

Using curl:
```bash
curl -H "Authorization: Bearer TOKEN" \
     http://127.0.0.1:8000/api/courses/
```

### Browser Console Debugging

```javascript
// Check current auth state
Auth.isAuthenticated      // true/false
Auth.getCurrentUser()     // User object

// Make test API calls
API.get('/courses/')
API.post('/auth/login/', {username: '...', password: '...'})

// Check debug info
window.getDebugInfo()

// Access APIs directly
window.AppAPI.student.getAdmission()
window.AppAPI.library.getBooks()
```

## Performance Tips

### 1. Disable Debug Logging (Production)
```javascript
// In config.js
const DEBUG = false;
```

### 2. Optimize API Calls
```javascript
// Batch requests
Promise.all([
    StudentAPI.getAdmission(),
    StudentAPI.getCourses(),
    StudentAPI.getAttendance(),
])
```

### 3. Implement Caching
```javascript
// Cache user profile
let cachedProfile = null;

async function getProfile() {
    if (cachedProfile) return cachedProfile;
    cachedProfile = await AuthAPI.getProfile();
    return cachedProfile;
}
```

### 4. Lazy Load Pages
Load pages only when needed to reduce initial load time.

## Production Deployment

### 1. Build minified versions

Use minification tools:
```bash
# CSS minification
cleancss assets/css/style.css -o assets/css/style.min.css

# JS minification
terser assets/js/app.js -o assets/js/app.min.js
```

### 2. Update HTML to use minified files
```html
<link rel="stylesheet" href="assets/css/style.min.css">
<script src="assets/js/app.min.js"></script>
```

### 3. Configure for HTTPS
```javascript
CONFIG.API_BASE_URL = 'https://api.example.com/api'
```

### 4. Add Service Worker for PWA
Create `frontend/service-worker.js` for offline support.

## Support Resources

- **Documentation**: See README.md and API_DOCUMENTATION.md
- **Django Docs**: https://docs.djangoproject.com
- **MDN Web Docs**: https://developer.mozilla.org
- **CORS Issues**: https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS

## Useful Commands

```bash
# Clear browser cache
# Chrome: Ctrl+Shift+Delete
# Firefox: Ctrl+Shift+Delete
# Safari: Cmd+Option+E

# Test local server
python -m http.server 8080

# Test API endpoint
curl http://127.0.0.1:8000/api/courses/

# Monitor Django logs
tail -f logs/django.log

# Clear Django cache
python manage.py clear_cache
```

## Quick Checklist

- [ ] Backend running on http://127.0.0.1:8000
- [ ] Frontend running on http://localhost:8080
- [ ] CORS configured in Django
- [ ] API endpoints created
- [ ] Demo data created (`python manage.py create_dummy_data`)
- [ ] Can login with credentials
- [ ] Dashboard loads without errors
- [ ] API calls visible in Network tab
- [ ] Console has no errors
- [ ] Local storage has tokens

## Still Having Issues?

Check the following in order:

1. **Backend Status**
   ```bash
   # Verify server is running
   curl http://127.0.0.1:8000/admin/
   ```

2. **API Availability**
   ```bash
   # Test API endpoint
   curl http://127.0.0.1:8000/api/courses/
   ```

3. **Frontend Connectivity**
   - Open DevTools
   - Check Network tab
   - Look for failing requests

4. **Database**
   ```bash
   # Check migrations
   python manage.py showmigrations
   
   # Check dummy data
   python manage.py shell
   # >>> from apps.accounts.models import User
   # >>> User.objects.all()
   ```

5. **Logs**
   - Check Django console for errors
   - Check browser console for errors
   - Check browser network tab for failed requests

## Contact & Support

For further assistance:
- Review API_DOCUMENTATION.md
- Check browser console messages
- Verify all setup steps
- Try alternative setup method
