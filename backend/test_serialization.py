#!/usr/bin/env python
"""
Test script to check activity creation and retrieval with proper serialization
"""
import os
import sys
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import Proyek, Pekerjaan, Aktivitas, User
from api.serializers import ProyekSerializer, PekerjaanSerializer, AktivitasSerializer
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory
from django.contrib.auth import get_user_model

print("=" * 80)
print("TESTING SERIALIZATION AND API RESPONSE")
print("=" * 80)

User = get_user_model()

# Get test data
projects = Proyek.objects.all()
if not projects:
    print("❌ No projects found")
    sys.exit(1)

project = projects.first()
print(f"✅ Project: {project.id} - {project.nama}")

works = Pekerjaan.objects.filter(proyek=project)
if not works:
    print("❌ No works found in project")
    sys.exit(1)

work = works.first()
print(f"✅ Work: {work.id} - {work.nama}")

# Get or create a user for context
user = User.objects.first()
factory = APIRequestFactory()

# Test 1: Serialize the work
print("\n" + "=" * 80)
print("TEST 1: SERIALIZE WORK WITH ACTIVITIES")
print("=" * 80)

# Create a proper DRF Request object for context
drf_request = factory.get('/')
drf_request = Request(drf_request)

serializer = PekerjaanSerializer(work, context={'request': drf_request})
work_data = serializer.data

print(f"Work name: {work_data.get('nama')}")
print(f"Activities in work: {len(work_data.get('aktivitas', []))}")
for act in work_data.get('aktivitas', []):
    print(f"  - {act['id']}: {act['nama']}")

# Test 2: Serialize the project
print("\n" + "=" * 80)
print("TEST 2: SERIALIZE PROJECT WITH WORKS AND ACTIVITIES")
print("=" * 80)

drf_request = factory.get('/')
drf_request = Request(drf_request)

serializer = ProyekSerializer(project, context={'request': drf_request})
project_data = serializer.data

print(f"Project name: {project_data.get('nama')}")
print(f"Works in project: {len(project_data.get('pekerjaan', []))}")
for work_data in project_data.get('pekerjaan', []):
    print(f"  Work: {work_data['id']} - {work_data['nama']}")
    print(f"    Activities: {len(work_data.get('aktivitas', []))}")
    for act in work_data.get('aktivitas', []):
        print(f"      - {act['id']}: {act['nama']}")

# Test 3: Create a new activity and serialize
print("\n" + "=" * 80)
print("TEST 3: CREATE NEW ACTIVITY AND SERIALIZE")
print("=" * 80)

new_activity = Aktivitas.objects.create(
    pekerjaan=work,
    nama='Serialization Test Activity',
    waktu_pelaksanaan='2026-06-01T14:30:00',
    pelaksana='Test Executor'
)
print(f"✅ Created activity: {new_activity.id}")

# Refresh work from DB to see the new activity
work_fresh = Pekerjaan.objects.get(id=work.id)
drf_request = factory.get('/')
drf_request = Request(drf_request)

serializer = PekerjaanSerializer(work_fresh, context={'request': drf_request})
work_data_after = serializer.data

print(f"Activities in work (after creating new one): {len(work_data_after.get('aktivitas', []))}")
for act in work_data_after.get('aktivitas', []):
    print(f"  - {act['id']}: {act['nama']}")
    if act['id'] == new_activity.id:
        print(f"    ✅ NEW ACTIVITY FOUND IN SERIALIZED DATA!")

# Test 4: Check if issue is with prefetch_related
print("\n" + "=" * 80)
print("TEST 4: CHECK PREFETCH_RELATED")
print("=" * 80)

# Without prefetch
work_no_prefetch = Pekerjaan.objects.get(id=work.id)
activities_no_prefetch = list(work_no_prefetch.aktivitas.all())
print(f"Activities (no prefetch): {len(activities_no_prefetch)}")

# With prefetch
work_with_prefetch = Pekerjaan.objects.prefetch_related('aktivitas__bukti').get(id=work.id)
activities_with_prefetch = list(work_with_prefetch.aktivitas.all())
print(f"Activities (with prefetch): {len(activities_with_prefetch)}")

# Serialize with prefetch
project_with_prefetch = Proyek.objects.prefetch_related('pekerjaan__aktivitas__bukti').get(id=project.id)
drf_request = factory.get('/')
drf_request = Request(drf_request)

serializer = ProyekSerializer(project_with_prefetch, context={'request': drf_request})
project_data_prefetch = serializer.data

print(f"\nActivities in project (with prefetch):")
for work_data in project_data_prefetch.get('pekerjaan', []):
    if work_data['id'] == work.id:
        print(f"  Work {work.id}: {len(work_data.get('aktivitas', []))} activities")
        for act in work_data.get('aktivitas', []):
            print(f"    - {act['id']}: {act['nama']}")

print("\n" + "=" * 80)
print("TEST COMPLETE")
print("=" * 80)
