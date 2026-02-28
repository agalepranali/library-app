"""
Utility functions for ID generation, Excel export, etc.
"""

import uuid
import random
import string
from datetime import datetime
from decimal import Decimal
import io
from django.http import HttpResponse

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    Workbook = None
    Font = PatternFill = Alignment = Border = Side = None
    get_column_letter = None

try:
    import pandas as pd
except ImportError:
    pd = None

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.units import inch
except ImportError:
    letter = A4 = colors = None
    getSampleStyleSheet = ParagraphStyle = None
    SimpleDocTemplate = Table = TableStyle = Paragraph = Spacer = None
    inch = None


def generate_student_id(year=None):
    """
    Generate unique student ID
    Format: ABY2026001, ABY2026002, etc.
    """
    if year is None:
        year = datetime.now().year
    
    # ABY + Year + Sequential number
    from apps.accounts.models import User
    from apps.admission.models import Admission
    
    existing_count = Admission.objects.filter(
        admission_date__year=year
    ).count()
    
    sequential = str(existing_count + 1).zfill(3)
    student_id = f"ABY{year}{sequential}"
    
    return student_id


def generate_login_id(first_name, last_name):
    """
    Generate login ID from student name
    Format: rahul123, priya456, etc. (first name + random digits)
    """
    base_id = (first_name.lower() + last_name[0].lower()).replace(" ", "")
    random_digits = ''.join(random.choices(string.digits, k=3))
    return base_id + random_digits


def generate_password(length=8):
    """
    Generate secure temporary password
    Contains uppercase, lowercase, digits, and special characters
    """
    characters = string.ascii_uppercase + string.ascii_lowercase + string.digits + "!@#$%"
    password = ''.join(random.choice(characters) for _ in range(length))
    return password


def export_admissions_to_excel(admissions):
    """
    Export admission records to Excel file
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Admissions"
    
    # Define headers
    headers = [
        'Admission Date', 'Student ID', 'Student Name', 'Email', 'Phone',
        'Course', 'Class', 'DOB', 'Gender', 'City', 'Status', 'Registration Paid'
    ]
    
    # Add headers with styling
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Add data
    for row_num, admission in enumerate(admissions, 2):
        ws.cell(row=row_num, column=1).value = admission.admission_date
        ws.cell(row=row_num, column=2).value = admission.student_id
        ws.cell(row=row_num, column=3).value = admission.student.get_full_name()
        ws.cell(row=row_num, column=4).value = admission.email_address
        ws.cell(row=row_num, column=5).value = admission.contact_number
        ws.cell(row=row_num, column=6).value = admission.course.name if admission.course else "-"
        ws.cell(row=row_num, column=7).value = admission.course.level if admission.course else "-"
        ws.cell(row=row_num, column=8).value = admission.date_of_birth
        ws.cell(row=row_num, column=9).value = admission.get_gender_display()
        ws.cell(row=row_num, column=10).value = admission.city
        ws.cell(row=row_num, column=11).value = admission.get_status_display()
        ws.cell(row=row_num, column=12).value = "Yes" if admission.registration_paid else "No"
    
    # Adjust column widths
    for col_num, header in enumerate(headers, 1):
        ws.column_dimensions[get_column_letter(col_num)].width = 15
    
    # Return as HTTP response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename="admissions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    wb.save(response)
    return response


def export_admissions_to_csv(admissions):
    """
    Export admission records to CSV file
    """
    import csv
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="admissions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response)
    
    # Headers
    writer.writerow([
        'Admission Date', 'Student ID', 'Student Name', 'Email', 'Phone',
        'Course', 'Class', 'DOB', 'Gender', 'City', 'Status', 'Registration Paid'
    ])
    
    # Data
    for admission in admissions:
        writer.writerow([
            admission.admission_date,
            admission.student_id,
            admission.student.get_full_name(),
            admission.email_address,
            admission.contact_number,
            admission.course.name if admission.course else "-",
            admission.course.level if admission.course else "-",
            admission.date_of_birth,
            admission.get_gender_display(),
            admission.city,
            admission.get_status_display(),
            "Yes" if admission.registration_paid else "No",
        ])
    
    return response


def generate_admission_receipt_pdf(admission):
    """
    Generate PDF receipt for admission
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72,
                            topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=30,
        alignment=1  # 1 = center
    )
    
    # Title
    title = Paragraph("Abhyas Academy Akola<br/>Admission Receipt", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.3 * inch))
    
    # Receipt details
    data = [
        ['Receipt Number:', admission.admission_number],
        ['Student ID:', admission.student_id],
        ['Date:', admission.admission_date.strftime('%d-%m-%Y')],
        ['Student Name:', admission.student.get_full_name()],
        ['Email:', admission.email_address],
        ['Phone:', admission.contact_number],
        ['Course:', admission.course.name if admission.course else 'N/A'],
        ['Total Fee:', f'₹ {admission.total_fee}'],
        ['Registration Fee:', f'₹ {admission.registration_fee}'],
        ['Registration Paid:', 'Yes' if admission.registration_paid else 'No'],
    ]
    
    table = Table(data, colWidths=[2.5 * inch, 3.5 * inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 0.5 * inch))
    
    # Footer
    footer_text = Paragraph(
        f"<i>This is a computer-generated receipt. No signature required.<br/>"
        f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}</i>",
        styles['Normal']
    )
    elements.append(footer_text)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


def calculate_student_grade(percentage):
    """
    Calculate grade based on percentage
    """
    if percentage >= 90:
        return 'A+'
    elif percentage >= 80:
        return 'A'
    elif percentage >= 70:
        return 'B'
    elif percentage >= 60:
        return 'C'
    elif percentage >= 50:
        return 'D'
    else:
        return 'F'


def send_admission_confirmation_email(admission, url):
    """
    Send admission confirmation email to student
    """
    from django.core.mail import send_mail
    from django.conf import settings
    
    subject = "Admission Confirmation - Abhyas Academy Akola"
    message = f"""
    Dear {admission.student.get_full_name()},
    
    Congratulations! Your admission to Abhyas Academy Akola has been processed successfully.
    
    Your Admission Details:
    - Student ID: {admission.student_id}
    - Login ID: {admission.student.username}
    - Course: {admission.course.name if admission.course else 'N/A'}
    - Registration Fee: ₹{admission.registration_fee}
    
    Please complete the payment to activate your account.
    Payment Link: {url}
    
    For any queries, contact us at:
    Email: {settings.DEFAULT_FROM_EMAIL}
    
    Best Regards,
    Abhyas Academy Management
    """
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[admission.email_address],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Email sending failed: {str(e)}")
        return False


def get_student_performance_summary(student):
    """
    Get student performance summary
    """
    from apps.academics.models import TestResult, Attendance
    
    summary = {
        'total_tests': 0,
        'average_score': 0,
        'highest_score': 0,
        'lowest_score': 0,
        'attendance_percentage': 0,
        'total_attendance': 0,
    }
    
    # Get test results
    test_results = TestResult.objects.filter(student=student)
    if test_results.exists():
        summary['total_tests'] = test_results.count()
        summary['average_score'] = test_results.aggregate(
            avg_percentage=models.Avg('percentage')
        )['avg_percentage'] or 0
        summary['highest_score'] = test_results.aggregate(
            max_percentage=models.Max('percentage')
        )['max_percentage'] or 0
        summary['lowest_score'] = test_results.aggregate(
            min_percentage=models.Min('percentage')
        )['min_percentage'] or 0
    
    # Get attendance
    attendance = Attendance.objects.filter(student=student)
    if attendance.exists():
        present_count = attendance.filter(status='present').count()
        summary['total_attendance'] = attendance.count()
        summary['attendance_percentage'] = (present_count / summary['total_attendance']) * 100 if summary['total_attendance'] > 0 else 0
    
    return summary
