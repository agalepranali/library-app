import os
import django
import sys

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abhyas_academy.settings')
django.setup()

from apps.core.models import Gallery

print(f"Total Gallery items: {Gallery.objects.count()}")
for item in Gallery.objects.all():
    print(f"ID: {item.id}, Title: {item.title}, Published: {item.is_published}, Image: {item.image.name if item.image else 'None'}")
