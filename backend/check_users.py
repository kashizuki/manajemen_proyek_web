#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import User

print("="*60)
print("  CHECKING USERS IN DATABASE")
print("="*60)

users = User.objects.all()
print(f"\nTotal users: {users.count()}")

if users.count() > 0:
    print("\nUser list:")
    for user in users:
        print(f"  - Email: {user.email}")
        print(f"    Name: {user.nama}")
        print(f"    Active: {user.is_active}")
        print()
else:
    print("\n⚠️  No users found in database!")
    print("\nTo create a test user, run:")
    print("  python create_test_user.py")
