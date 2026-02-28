#!/bin/bash
echo "===== Abhyas Academy Setup Script (Linux/macOS) ====="
echo ""

echo "Step 1: Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "Step 2: Installing dependencies..."
pip install -r requirements.txt

echo "Step 3: Running migrations..."
python manage.py makemigrations
python manage.py migrate

echo ""
echo "Step 4: Creating superuser..."
echo "Please enter superuser details:"
python manage.py createsuperuser

echo ""
echo "Setup complete! To start the server, run:"
echo "source venv/bin/activate"
echo "python manage.py runserver"
echo ""
echo "Access the application at: http://localhost:8000"
echo "Admin panel: http://localhost:8000/admin/"
