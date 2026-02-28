# Abhyas Academy - Frontend

A comprehensive Single Page Application (SPA) frontend for the Abhyas Academy student management system. Built with vanilla JavaScript, HTML, and CSS with no external dependencies.

## Features

### 🔐 Authentication
- Login/Logout functionality
- Role-based access control (Student, Teacher, Parent, Admin)
- Session management with local storage
- Auto-logout on token expiration

### 📊 Role-Specific Dashboards
- **Student Dashboard**: View courses, attendance, results, fees
- **Teacher Dashboard**: Mark attendance, submit grades, manage courses
- **Parent Dashboard**: Monitor child's performance
- **Admin Dashboard**: Manage students, admissions, payments

### 📚 Core Modules

#### Academics
- View enrolled courses
- Track attendance records with percentage statistics
- View test results with grades
- Subject-wise performance

#### Library
- Search and browse library books
- Issue/return books
- Track issued books
- Real-time book availability

#### Payments
- Payment history and status
- Fee tracking
- Payment amount calculations
- Payment method display

#### Profile
- View personal information
- Family details
- Contact information
- Account creation date

## Setup

### 1. Install Python Dependencies
```bash
cd abhyas_academy
pip install -r requirements.txt
```

### 2. Run Django Server
```bash
python manage.py migrate
python manage.py runserver
```
Server runs at: `http://127.0.0.1:8000`

### 3. Open Frontend
Simply open `frontend/index.html` in a web browser or serve via a local server:

```bash
# Using Python
python -m http.server 8080

# Or using Live Server VS Code extension
# Or any local server like ngrok
```

Then navigate to: `http://localhost:8080/frontend/`

## Configuration

Edit `frontend/assets/js/config.js` to configure:

```javascript
CONFIG.API_BASE_URL = 'http://127.0.0.1:8000/api'  // Django API endpoint
CONFIG.ITEMS_PER_PAGE = 10                         // Pagination items
CONFIG.HTTP_TIMEOUT = 30000                        // Request timeout in ms
```

## Directory Structure

```
frontend/
├── index.html                      # Main HTML file
├── assets/
│   ├── css/
│   │   ├── style.css              # Main styles
│   │   └── responsive.css         # Mobile responsive styles
│   └── js/
│       ├── config.js              # Configuration
│       ├── api.js                 # API service layer
│       ├── auth.js                # Authentication module
│       ├── ui.js                  # UI utilities
│       ├── dashboard.js           # Dashboard logic
│       ├── profile.js             # Profile page
│       ├── courses.js             # Courses page
│       ├── attendance.js          # Attendance page
│       ├── results.js             # Results page
│       ├── library.js             # Library module
│       ├── payments.js            # Payments module
│       └── app.js                 # Main app initialization
└── README.md                       # This file
```

## Demo Credentials

### Admin
- Email: `admin@academy.com`
- Password: `admin@123`

### Student
- Email: `student_1@academy.com`
- Password: `student@123`

### Teacher
- Email: `teacher_1@academy.com`
- Password: `teacher@123`

### Parent
- Email: `parent_1@academy.com`
- Password: `parent@123`

(Replace `1` with `2` or `3` for other users)

## API Integration

### Authentication Flow
```javascript
// Login
await AuthAPI.login(email, password);

// Logout
await AuthAPI.logout();

// Get Profile
const profile = await AuthAPI.getProfile();
```

### Student Endpoints
```javascript
// Get admission details
const admission = await StudentAPI.getAdmission();

// Get attendance records
const attendance = await StudentAPI.getAttendance();

// Get test results
const results = await StudentAPI.getResults();

// Get courses
const courses = await StudentAPI.getCourses();
```

### Library Endpoints
```javascript
// Search books
const books = await LibraryAPI.searchBooks('Mathematics');

// Get all books
const books = await LibraryAPI.getBooks();

// Issue a book
await LibraryAPI.issueBook(bookId);

// Return a book
await LibraryAPI.returnBook(bookId);

// Get my issued books
const myBooks = await LibraryAPI.getMyBooks();
```

### Payments Endpoints
```javascript
// Get payment history
const payments = await PaymentAPI.getPayments();

// Get payment detail
const payment = await PaymentAPI.getPaymentDetail(paymentId);

// Initiate payment
const paymentOrder = await PaymentAPI.initiatePayment(data);

// Verify payment
await PaymentAPI.verifyPayment(data);
```

## UI Components

### Utility Functions

```javascript
// Show notification
showToast('Message', 'success|error|warning|info');

// Format date
formatDate('2026-02-24');  // → "24 February 2026"

// Format currency
formatCurrency(5000);      // → "₹5,000.00"

// Format percentage
formatPercentage(92.5);    // → "92.5%"

// Get status badge
getStatusBadge('present'); // → HTML badge element

// Create card
createCard('Title', 'Content', 'Footer');

// Create table
createTable(headers, rows);
```

### Navigation

```javascript
// Navigate to page
navigateToPage('dashboard');
navigateToPage('courses');
navigateToPage('attendance');
navigateToPage('results');
navigateToPage('library');
navigateToPage('payments');
navigateToPage('profile');
```

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Performance

- No external dependencies
- Lightweight CSS (~30KB)
- Modular JavaScript (~50KB total)
- Responsive design
- Mobile-first approach

## Security

- Local storage for tokens
- Bearer token authentication
- CORS handling
- XSS prevention with HTML escaping
- CSRF token support

## Debugging

Enable debug mode in console:
```javascript
window.getDebugInfo();  // Get application state
window.AppAPI;          // Direct API access
```

## Error Handling

- Global error handler
- API error responses
- Network timeout handling
- User-friendly error messages
- Automatic retry on failure

## Features Coming Soon

- [ ] Real-time notifications
- [ ] Dark mode
- [ ] Progressive Web App (PWA)
- [ ] Offline support
- [ ] Two-factor authentication
- [ ] Advanced search filters
- [ ] Data export (PDF/Excel)
- [ ] Student activity feed
- [ ] Timetable management
- [ ] Assignment submission

## Troubleshooting

### API Connection Issues
1. Ensure Django server is running on `http://127.0.0.1:8000`
2. Check CORS settings in Django settings.py
3. Verify API_BASE_URL in config.js

### Login Issues
1. Verify demo credentials match database
2. Check browser console for error messages
3. Clear browser cache and try again

### Data Not Loading
1. Check browser's Network tab for failed requests
2. Verify API endpoints exist
3. Check user permissions for the requested data

## Development

### Adding New Pages
1. Create HTML template in index.html
2. Create module file in `assets/js/`
3. Export init function
4. Add to navigation menu
5. Update CONFIG.ROLE_MENUS

### Modifying API Calls
1. Update endpoints in `api.js`
2. Add new methods to respective API classes
3. Update `config.js` endpoints

### Styling Changes
1. Modify `assets/css/style.css`
2. Update `assets/css/responsive.css` for responsive changes
3. Use CSS variables for consistency

## License

© 2026 Abhyas Academy. All rights reserved.

## Support

For issues or questions, contact: support@abhyas-academy.com
