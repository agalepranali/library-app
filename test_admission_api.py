#!/usr/bin/env python
"""
Test script for Admission API
Run this from the abhyas_academy directory to test the fixed admission API
"""

import os
import sys
import django
import json

# Setup Django
sys.path.insert(0, 'abhyas_academy')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abhyas_academy.settings')
django.setup()

from rest_framework.test import APIClient
from apps.accounts.models import User
from rest_framework.authtoken.models import Token
from apps.admission.models import Admission

def test_admission_api():
    """Test the admission API endpoint"""
    print("="*60)
    print("Testing Admission API Endpoint")
    print("="*60)
    
    # Create or get a test user
    user = User.objects.first()
    if not user:
        print("ERROR: No users in database!")
        return False
    
    print(f"\n1. Test User: {user.username} (role: {getattr(user, 'role', 'unknown')})")
    
    # Get or create token
    token, created = Token.objects.get_or_create(user=user)
    print(f"   Token: {token.key[:20]}... (created: {created})")
    
    # Initialize API client
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
    
    # Test GET /api/admission/
    print("\n2. Testing GET /api/admission/")
    try:
        response = client.get('/api/admission/')
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json() if hasattr(response, 'json') else response.data
            print(f"   Response Count: {len(data)}")
            
            if data:
                print("\n3. Sample Response Data:")
                print(json.dumps(data[0], indent=2, default=str))
                
                # Validate response structure
                required_fields = ['id', 'student_name', 'course_name', 'status', 'admission_date']
                missing_fields = [f for f in required_fields if f not in data[0]]
                
                if missing_fields:
                    print(f"\n   WARNING: Missing fields: {missing_fields}")
                else:
                    print(f"\n   ✓ All required fields present")
            else:
                print("   No admissions in database (this is OK)")
            
            print("\n✓ API Test PASSED")
            return True
        else:
            print(f"   ERROR: Unexpected status code {response.status_code}")
            print(f"   Response: {response.data if hasattr(response, 'data') else response.content}")
            return False
            
    except Exception as e:
        print(f"   ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_admission_api()
    sys.exit(0 if success else 1)
