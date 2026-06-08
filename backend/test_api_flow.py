#!/usr/bin/env python
"""
Test script to simulate the API flow of creating an activity and retrieving the project
"""
import os
import sys
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth import get_user_model
from api.models import Proyek, Pekerjaan, Aktivitas
from api.views import ProyekViewSet, PekerjaanViewSet, AktivitasViewSet
from rest_framework.test import APIRequestFactory, force_authenticate
from rest_framework import status

print("=" * 80)
print("SIMULATING API FLOW")
print("=" * 80)

# Setup
User = get_user_model()
factory = APIRequestFactory()
user = User.objects.first()
if not user:
    print("❌ No users found. Creating test user...")
    user = User.objects.create_user(
        email='test@test.com',
        nim='123456',
        nama='Test User',
        password='testpass'
    )
    print(f"✅ Created user: {user.email}")

# Get or create test project and work
projects = Proyek.objects.all()
if not projects:
    project = Proyek.objects.create(
        id='api_test_proj',
        user=user,
        nama='API Test Project',
        deskripsi='Test',
        lokasi='Test Location',
        tanggal_mulai='2026-06-01',
        tanggal_selesai='2026-06-30',
        pelaksana='Test',
        pengawas='Test'
    )
else:
    project = projects.first()

works = Pekerjaan.objects.filter(proyek=project)
if not works:
    work = Pekerjaan.objects.create(
        id='api_test_work',
        proyek=project,
        nama='API Test Work',
        kategori='engineering',
        deskripsi='Test',
        lokasi='Test Location',
        tanggal_mulai='2026-06-01',
        tanggal_selesai='2026-06-30',
        pelaksana='Test',
        pengawas='Test'
    )
else:
    work = works.first()

print(f"Project ID: {project.id}")
print(f"Work ID: {work.id}")

# Step 1: Create activity via API
print("\n" + "=" * 80)
print("STEP 1: CREATE ACTIVITY VIA API")
print("=" * 80)

viewset = AktivitasViewSet()
request = factory.post(
    '/api/aktivitas/',
    {
        'id_pekerjaan': work.id,
        'nama': 'Test Activity',
        'waktu_pelaksanaan': '2026-06-01T10:00:00',
        'pelaksana': 'Test Executor',
    },
    format='json'
)
force_authenticate(request, user=user)
request.method = 'POST'

# Call create method
response = viewset.create(request)
print(f"Response status: {response.status_code}")
print(f"Response data keys: {list(response.data.keys()) if hasattr(response.data, 'keys') else 'N/A'}")
if hasattr(response.data, 'get'):
    if response.status_code != 201:
        print(f"❌ Error response: {response.data}")
    print(f"Activity ID in response: {response.data.get('id', 'NOT FOUND')}")
    print(f"Activity name in response: {response.data.get('nama', 'NOT FOUND')}")

activity_id = response.data.get('id') if hasattr(response.data, 'get') else None
print(f"\n✅ Activity created with ID: {activity_id}")

# Step 2: Get the work via API to see if activity is included
print("\n" + "=" * 80)
print("STEP 2: RETRIEVE WORK VIA API")
print("=" * 80)

viewset = PekerjaanViewSet()
request = factory.get(f'/api/pekerjaan/{work.id}/')
force_authenticate(request, user=user)

# Get kwargs for retrieve method
response = viewset.retrieve(request, pk=work.id)
print(f"Response status: {response.status_code}")
print(f"Work name: {response.data.get('nama', 'NOT FOUND')}")
print(f"Number of activities in work: {len(response.data.get('aktivitas', []))}")
print(f"Activity IDs in work: {[a['id'] for a in response.data.get('aktivitas', [])]}")

# Check if our created activity is there
created_activity_found = any(a['id'] == activity_id for a in response.data.get('aktivitas', []))
print(f"✅ Created activity found in work response: {created_activity_found}")

# Step 3: Get the project via API
print("\n" + "=" * 80)
print("STEP 3: RETRIEVE PROJECT VIA API")
print("=" * 80)

viewset = ProyekViewSet()
request = factory.get(f'/api/proyek/{project.id}/')
force_authenticate(request, user=user)

response = viewset.retrieve(request, pk=project.id)
print(f"Response status: {response.status_code}")
print(f"Project name: {response.data.get('nama', 'NOT FOUND')}")
print(f"Number of works in project: {len(response.data.get('pekerjaan', []))}")

for work_data in response.data.get('pekerjaan', []):
    print(f"\nWork {work_data['id']}: {work_data['nama']}")
    print(f"  Activities: {len(work_data.get('aktivitas', []))}")
    for activity_data in work_data.get('aktivitas', []):
        print(f"    - {activity_data['id']}: {activity_data['nama']}")
        if activity_data['id'] == activity_id:
            print(f"      ✅ FOUND OUR CREATED ACTIVITY!")

# Step 4: Direct database check
print("\n" + "=" * 80)
print("STEP 4: DIRECT DATABASE CHECK")
print("=" * 80)

db_activities = Aktivitas.objects.filter(pekerjaan=work)
print(f"Total activities in database: {db_activities.count()}")
for act in db_activities:
    print(f"  - {act.id}: {act.nama}")

print("\n" + "=" * 80)
print("TEST COMPLETE")
print("=" * 80)
