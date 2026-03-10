#!/usr/bin/env python
import os
import sys
import sqlite3

# Change to abhyas_academy directory
os.chdir(os.path.join(os.path.dirname(__file__), 'abhyas_academy'))

import django
os.environ['DJANGO_SETTINGS_MODULE'] = 'abhyas_academy.settings'
django.setup()

from django.conf import settings

db_path = settings.DATABASES['default']['NAME']
print(f"Database path: {db_path}")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [t[0] for t in cursor.fetchall()]

print(f"\nTotal tables: {len(tables)}")
print("\nTables:")
for table in tables:
    print(f"  - {table}")

syllabi_exists = 'syllabi' in tables
print(f"\n✓ Syllabi table exists: {syllabi_exists}" if syllabi_exists else f"\n✗ Syllabi table MISSING")

if not syllabi_exists:
    print("\nAttempting to create syllabi table...")
    try:
        # Try to create the table from the model
        from django.db import connection
        with connection.schema_editor() as schema_editor:
            from apps.academics.models import Syllabus
            schema_editor.create_model(Syllabus)
        print("✓ Syllabi table created!")
    except Exception as e:
        print(f"✗ Failed to create table: {str(e)}")

conn.close()

