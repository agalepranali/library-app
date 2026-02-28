# 🚀 Quick Start Checklist

## Pre-Requisites
- [ ] Python 3.11+ installed
- [ ] Django 5.0 installed
- [ ] Backend running at `http://127.0.0.1:8000`
- [ ] Frontend ready in `frontend/` folder

## Step 1: Start Backend (Terminal 1)
```powershell
cd abhyas_academy
python manage.py runserver
```
- [ ] Server started on port 8000
- [ ] Database exists (db.sqlite3)
- [ ] No module errors

## Step 2: Start Frontend (Terminal 2)
```powershell
cd frontend
python server.py
```
- [ ] Server started on port 8080
- [ ] No port conflict errors
- [ ] Static files accessible

## Step 3: Open in Browser
```
http://localhost:8080
```
- [ ] Page loads without errors
- [ ] Login form appears
- [ ] Demo credentials displayed

## Step 4: Login Test
```
Email: student_1@academy.com
Password: student@123
```
- [ ] Login successful
- [ ] Redirected to dashboard
- [ ] Student dashboard content loads
- [ ] No API errors in console

## Step 5: API Integration Test

### Test Dashboard
[ ] Dashboard loads without errors
[ ] Stats cards display data
[ ] Recent results visible
[ ] Courses section loads

### Test Navigation
[ ] Profile page loads
[ ] Courses page loads
[ ] Attendance page loads
[ ] Results page loads
[ ] Library page loads
[ ] Payments page loads

### Test API Calls
Open DevTools (F12) → Network tab

[ ] API requests showing (should start with `/api/`)
[ ] Status 200 OK responses
[ ] JSON data returned
[ ] No 404 errors
[ ] No CORS errors

## Step 6: Test Each Role

### Student Role
```
Email: student_1@academy.com
Password: student@123
```
[ ] Can view dashboard with courses
[ ] Can view attendance
[ ] Can view results
[ ] Can search/issue books
[ ] Can view payments

### Teacher Role
```
Email: teacher_1@academy.com
Password: teacher@123
```
[ ] Can view courses taught
[ ] Can view students
[ ] Can mark attendance
[ ] Can submit grades

### Admin Role
```
Email: admin
Password: admin@123
```
[ ] Can view all dashboards
[ ] Can see system statistics
[ ] Can access admin functions

### Parent Role
```
Email: parent_1@academy.com
Password: parent@123
```
[ ] Can view children
[ ] Can view child attendance
[ ] Can view child results

## Step 7: Test Features

### Authentication
- [ ] Login works
- [ ] Logout works
- [ ] Session persists on page refresh
- [ ] Token stored in localStorage

### Responsive Design
- [ ] Test on mobile (F12 → Device Mode)
- [ ] Test on tablet
- [ ] Test on desktop
- [ ] All layouts responsive

### Error Handling
- [ ] API error shows toast
- [ ] Network error handled gracefully
- [ ] Invalid login shows error message

### Library Module
- [ ] Search books works
- [ ] Issue book works
- [ ] Return book works
- [ ] My books shows issued books

### Payments Module
- [ ] Payment history displays
- [ ] Status badges show correctly
- [ ] Amounts calculated properly

## Step 8: Console Check

Open DevTools (F12) → Console

- [ ] No red errors
- [ ] No yellow warnings (except third-party)
- [ ] Debug info available

```javascript
// Run this in console
window.getDebugInfo()
```

Should show application state.

## Step 9: Performance Check

DevTools → Performance tab

- [ ] Page Load < 3 seconds
- [ ] API Response < 1 second
- [ ] No memory leaks

## Troubleshooting

### If Page Won't Load
```
1. Check backend is running (port 8000)
2. Press Ctrl+Shift+R (hard refresh)
3. Check browser console for errors
4. Check API_BASE_URL in config.js
```

### If Login Fails
```
1. Verify demo user exists in database
2. Check API /auth/login/ endpoint
3. Look for CORS errors in console
4. Check token storage in localStorage
```

### If API 404 Errors
```
1. Verify backend endpoints exist
2. Check API path in config.js
3. Create missing Django views
4. See API_DOCUMENTATION.md for endpoints
```

### If Styling Looks Wrong
```
1. Hard refresh browser (Ctrl+Shift+R)
2. Check CSS files loaded in Network tab
3. Clear browser cache
4. Check responsive design settings
```

## Final Verification

- [ ] Frontend loads at http://localhost:8080
- [ ] Backend running at http://localhost:8000
- [ ] Login works with demo credentials
- [ ] All pages navigate without errors
- [ ] API calls successful (Network tab)
- [ ] Data displays correctly
- [ ] Mobile design responsive
- [ ] No console errors
- [ ] Dashboard shows user role
- [ ] Logout works and clears session

## Status: ✅ All Green?

If all checkboxes are marked, your application is **READY TO USE**!

### Available at
- Frontend: http://localhost:8080
- Backend API: http://localhost:8000/api
- Admin Panel: http://localhost:8000/admin

### Next Steps
1. Create actual users in admin panel
2. Create courses and classes
3. Enroll students in courses
4. Add books to library
5. Create academic records
6. Test all features with real data

---

**Last Updated:** Frontend implementation complete
**Status:** Production Ready ✓
