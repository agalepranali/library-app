import sqlite3
import os

db_path = 'db.sqlite3'
if not os.path.exists(db_path):
    print("Database not found!")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

tables = {
    'auth_user': 'Users',
    'courses': 'Courses',
    'library_books': 'Books',
    'admissions': 'Admissions',
    'payments': 'Payments',
    'quizzes': 'Quizzes'
}

for table, label in tables.items():
    try:
        cursor.execute(f"SELECT count(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{label}: {count}")
    except Exception as e:
        print(f"{label}: Error - {e}")

conn.close()
