# Frontend API Integration Guide

## Overview

The frontend communicates with the Django backend via RESTful API endpoints. This document describes all available APIs and how to use them.

## Base URL

```
http://127.0.0.1:8000/api
```

## Authentication

All API requests must include an Authorization header with a Bearer token:

```
Authorization: Bearer {token}
```

The token is obtained during login and stored in local storage.

## Response Format

All API responses are in JSON format:

```json
{
    "success": true,
    "data": {},
    "message": "Success"
}
```

## Error Handling

Errors return appropriate HTTP status codes:

- `400` - Bad Request
- `401` - Unauthorized (token expired)
- `403` - Forbidden
- `404` - Not Found
- `500` - Server Error

## API Endpoints

### Authentication

#### Login
```
POST /auth/login/
```

**Request:**
```json
{
    "username": "student_1@academy.com",
    "password": "student@123"
}
```

**Response:**
```json
{
    "token": "eyJhbGc...",
    "user": {
        "id": "uuid",
        "username": "student_1",
        "email": "student_1@academy.com",
        "first_name": "Aarav",
        "last_name": "Kumar",
        "role": "student"
    }
}
```

**Usage:**
```javascript
const response = await AuthAPI.login('email@academy.com', 'password');
```

#### Logout
```
POST /auth/logout/
```

**Usage:**
```javascript
await AuthAPI.logout();
```

### User Profile

#### Get Profile
```
GET /users/profile/
```

**Response:**
```json
{
    "id": "uuid",
    "username": "student_1",
    "email": "student_1@academy.com",
    "first_name": "Aarav",
    "last_name": "Kumar",
    "phone": "9876543210",
    "date_of_birth": "2010-05-15",
    "gender": "M",
    "address": "Address...",
    "city": "Kolkata",
    "state": "West Bengal",
    "created_at": "2026-02-24T10:00:00Z"
}
```

**Usage:**
```javascript
const profile = await AuthAPI.getProfile();
```

#### Update Profile
```
PATCH /users/profile/
```

**Request:**
```json
{
    "phone": "9876543210",
    "address": "New Address"
}
```

**Usage:**
```javascript
await AuthAPI.updateProfile({
    phone: "9876543210"
});
```

### Courses

#### Get All Courses
```
GET /courses/
```

**Response:**
```json
[
    {
        "id": "uuid",
        "code": "CLK-10-EM",
        "name": "Class 10 - English Medium",
        "level": "10th",
        "medium": "english",
        "annual_fee": 70000,
        "description": "..."
    }
]
```

**Usage:**
```javascript
const courses = await StudentAPI.getCourses();
```

#### Get Course Subjects
```
GET /courses/{course_id}/subjects/
```

**Response:**
```json
[
    {
        "id": "uuid",
        "code": "MAT101",
        "name": "Mathematics",
        "total_marks": 100,
        "passing_marks": 33
    }
]
```

**Usage:**
```javascript
const subjects = await StudentAPI.getSubjects(courseId);
```

### Admission

#### Get Admission Details
```
GET /admission/
```

**Response:**
```json
{
    "id": "uuid",
    "admission_number": "ADM20260001",
    "admission_student_id": "STU20260001",
    "student_id": "uuid",
    "course_id": "uuid",
    "course_name": "Class 10",
    "status": "active",
    "admission_date": "2026-01-15",
    "total_fee": 70000
}
```

**Usage:**
```javascript
const admission = await StudentAPI.getAdmission();
```

### Attendance

#### Get Student Attendance
```
GET /attendance/student/
```

**Response:**
```json
{
    "results": [
        {
            "id": "uuid",
            "date": "2026-02-24",
            "subject_name": "Mathematics",
            "status": "present",
            "notes": ""
        }
    ],
    "percentage": 95.5
}
```

**Response Fields:**
- `status`: present, absent, leave, late

**Usage:**
```javascript
const attendance = await StudentAPI.getAttendance();
```

#### Mark Attendance (Teacher)
```
POST /attendance/
```

**Request:**
```json
{
    "student_id": "uuid",
    "subject_id": "uuid",
    "date": "2026-02-24",
    "status": "present",
    "notes": ""
}
```

**Usage:**
```javascript
await TeacherAPI.markAttendance({
    student_id: "uuid",
    subject_id: "uuid",
    status: "present"
});
```

### Test Results

#### Get Student Results
```
GET /results/student/
```

**Response:**
```json
{
    "results": [
        {
            "id": "uuid",
            "subject_name": "Mathematics",
            "test_type": "unit",
            "obtained_marks": 85,
            "total_marks": 100,
            "percentage": 85,
            "grade": "A",
            "test_date": "2026-02-20",
            "remarks": "Good"
        }
    ]
}
```

**Test Types:** unit, midterm, final, assignment, quiz

**Grades:** A+, A, B, C, D, F

**Usage:**
```javascript
const results = await StudentAPI.getResults();
```

#### Submit Result (Teacher)
```
POST /results/
```

**Request:**
```json
{
    "student_id": "uuid",
    "subject_id": "uuid",
    "test_type": "unit",
    "obtained_marks": 85,
    "total_marks": 100,
    "test_date": "2026-02-20"
}
```

**Usage:**
```javascript
await TeacherAPI.submitResult({
    student_id: "uuid",
    subject_id: "uuid",
    obtained_marks: 85
});
```

### Library

#### Get Books
```
GET /library/books/
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `search`: Search query

**Response:**
```json
{
    "count": 100,
    "next": "url",
    "previous": null,
    "results": [
        {
            "id": "uuid",
            "title": "Mathematics for Class 10",
            "author": "R.D. Sharma",
            "isbn": "978-8-125-941395",
            "available_copies": 5,
            "total_copies": 5
        }
    ]
}
```

**Usage:**
```javascript
// Get all books
const books = await LibraryAPI.getBooks();

// Get specific page
const books = await LibraryAPI.getBooks(2);

// Search books
const results = await LibraryAPI.searchBooks('Mathematics');
```

#### Issue Book
```
POST /library/books/{book_id}/issue/
```

**Response:**
```json
{
    "id": "uuid",
    "book_id": "uuid",
    "student_id": "uuid",
    "issue_date": "2026-02-24",
    "due_date": "2026-03-10",
    "status": "issued"
}
```

**Usage:**
```javascript
const result = await LibraryAPI.issueBook(bookId);
```

#### Return Book
```
POST /library/books/{book_id}/return/
```

**Response:**
```json
{
    "id": "uuid",
    "return_date": "2026-02-28",
    "status": "returned"
}
```

**Usage:**
```javascript
const result = await LibraryAPI.returnBook(bookId);
```

#### Get My Books
```
GET /library/my-books/
```

**Response:**
```json
[
    {
        "id": "uuid",
        "title": "Mathematics for Class 10",
        "issue_date": "2026-02-24",
        "due_date": "2026-03-10",
        "status": "issued"
    }
]
```

**Usage:**
```javascript
const myBooks = await LibraryAPI.getMyBooks();
```

### Payments

#### Get Payments
```
GET /payments/
```

**Response:**
```json
{
    "results": [
        {
            "id": "uuid",
            "admission_id": "uuid",
            "amount": 70000,
            "payment_method": "online",
            "payment_status": "completed",
            "due_date": "2026-03-15",
            "payment_date": "2026-02-20"
        }
    ]
}
```

**Payment Status:** pending, completed, failed, refunded

**Usage:**
```javascript
const payments = await PaymentAPI.getPayments();
```

#### Initiate Payment
```
POST /payments/initiate/
```

**Request:**
```json
{
    "amount": 70000,
    "description": "Annual Fee"
}
```

**Response:**
```json
{
    "order_id": "order_xyz",
    "amount": 70000,
    "currency": "INR"
}
```

**Usage:**
```javascript
const order = await PaymentAPI.initiatePayment({
    amount: 70000
});
```

#### Verify Payment
```
POST /payments/verify/
```

**Request:**
```json
{
    "razorpay_order_id": "order_xyz",
    "razorpay_payment_id": "pay_xyz",
    "razorpay_signature": "sig_xyz"
}
```

**Usage:**
```javascript
await PaymentAPI.verifyPayment({
    razorpay_order_id: "order_xyz",
    razorpay_payment_id: "pay_xyz"
});
```

## Error Responses

**401 Unauthorized:**
```json
{
    "detail": "Invalid credentials"
}
```

**404 Not Found:**
```json
{
    "detail": "Resource not found"
}
```

**400 Bad Request:**
```json
{
    "field_name": ["Error message"]
}
```

**500 Server Error:**
```json
{
    "detail": "Internal server error"
}
```

## Rate Limiting

API requests are rate-limited to:
- 100 requests per minute per user
- 1000 requests per hour per user

Headers included in response:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1614067200
```

## Pagination

Large result sets are paginated:

```json
{
    "count": 150,
    "next": "http://api.example.com/endpoint/?page=2",
    "previous": null,
    "results": [...]
}
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 10, max: 100)

## Filtering & Sorting

Most endpoints support filtering and sorting:

```
GET /endpoint/?status=active&ordering=-created_at
```

## Date Format

All dates are in ISO 8601 format:
```
2026-02-24T10:30:00Z
```

## Retry Policy

Failed requests are automatically retried with exponential backoff:
- 1st retry: 100ms
- 2nd retry: 200ms
- 3rd retry: 400ms
- 4th retry: 800ms

## Webhook Events (Future)

Real-time updates via webhooks:
- `payment.completed`
- `admission.approved`
- `result.published`
- `book.returned`

## Best Practices

1. **Error Handling**: Always wrap API calls in try-catch
2. **Loading States**: Show spinners during requests
3. **Caching**: Cache frequently accessed data
4. **Pagination**: Always implement pagination for large datasets
5. **Timeouts**: Set appropriate timeouts (default: 30s)

## Example: Complete Flow

```javascript
// 1. Login
const auth = await AuthAPI.login('email@academy.com', 'password');
console.log('Logged in as:', auth.user.first_name);

// 2. Get profile
const profile = await AuthAPI.getProfile();
console.log('Profile:', profile);

// 3. Get student data
const admission = await StudentAPI.getAdmission();
const courses = await StudentAPI.getCourses();
const attendance = await StudentAPI.getAttendance();
const results = await StudentAPI.getResults();

// 4. Get library books
const books = await LibraryAPI.getBooks();
console.log('Available books:', books.count);

// 5. Issue a book
const issue = await LibraryAPI.issueBook(bookId);
console.log('Book issued:', issue.id);

// 6. Get payments
const payments = await PaymentAPI.getPayments();
console.log('Pending amount:', payments.reduce((sum, p) => 
    p.payment_status !== 'completed' ? sum + p.amount : sum, 0));

// 7. Logout
await AuthAPI.logout();
```

## Support

For API issues or questions:
- Check browser console for error messages
- Verify credentials
- Check API server status
- Review this documentation
