#!/usr/bin/env python
"""
Script untuk membuat user test
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import User

print("="*60)
print("  CREATE TEST USER")
print("="*60)

# Check if user already exists
test_email = "test@promanage.com"
if User.objects.filter(email=test_email).exists():
    print(f"\n✅ User '{test_email}' already exists!")
    user = User.objects.get(email=test_email)
    print(f"   Name: {user.nama}")
else:
    # Create test user
    user = User.objects.create_user(
        email=test_email,
        password="test123",
        nama="Test User",
        nim="123456789"
    )
    print(f"\n✅ Test user created successfully!")
    print(f"   Email: {test_email}")
    print(f"   Password: test123")
    print(f"   Name: {user.nama}")

print("\n" + "="*60)
print("  LOGIN CREDENTIALS")
print("="*60)
print(f"  Email: {test_email}")
print(f"  Password: test123")
print("="*60)
