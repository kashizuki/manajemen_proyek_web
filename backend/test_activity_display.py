#!/usr/bin/env python
"""
Test script to diagnose activity display issue
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.db import connection
from api.models import User, Proyek, Pekerjaan, Aktivitas
from api.serializers import ProyekSerializer
import json
from datetime import datetime

print("=" * 80)
print("TESTING ACTIVITY DISPLAY ISSUE")
print("=" * 80)

# Check if we have test data
projects = Proyek.objects.all()
print(f"\n1. Total projects in database: {projects.count()}")

if projects.count() == 0:
    print("\n❌ No projects found. Creating test data...")
    # Create test project
    user = User.objects.first()
    if not user:
        print("❌ No users found. Please create a user first.")
        sys.exit(1)
    
    project = Proyek.objects.create(
        id='test_proj_001',
        user=user,
        nama='Test Project',
        deskripsi='Test Description',
        lokasi='Test Location',
        tanggal_mulai='2026-06-01',
        tanggal_selesai='2026-06-30',
        pelaksana='Test Executor',
        pengawas='Test Supervisor'
    )
    print(f"✅ Created project: {project.id}")
else:
    project = projects.first()
    print(f"✅ Using existing project: {project.id}")

print("\n" + "=" * 80)
print("2. TESTING WORK (PEKERJAAN) RETRIEVAL")
print("=" * 80)

works = Pekerjaan.objects.filter(proyek=project)
print(f"Total works in project: {works.count()}")

if works.count() == 0:
    print("❌ No works found. Creating test work...")
    work = Pekerjaan.objects.create(
        id='test_work_001',
        proyek=project,
        nama='Test Work',
        kategori='engineering',
        deskripsi='Test Work Description',
        lokasi='Test Location',
        tanggal_mulai='2026-06-01',
        tanggal_selesai='2026-06-30',
        pelaksana='Test Executor',
        pengawas='Test Supervisor'
    )
    print(f"✅ Created work: {work.id}")
else:
    work = works.first()
    print(f"✅ Using existing work: {work.id}")

print("\n" + "=" * 80)
print("3. TESTING ACTIVITY CREATION AND RETRIEVAL")
print("=" * 80)

# Count existing activities
existing_activities = Aktivitas.objects.filter(pekerjaan=work)
print(f"Existing activities in work: {existing_activities.count()}")

# Create a test activity
print("\nCreating test activity...")
activity = Aktivitas.objects.create(
    id='test_activity_001',
    pekerjaan=work,
    nama='Test Activity',
    waktu_pelaksanaan='2026-06-01T10:00:00',
    pelaksana='Test Executor'
)
print(f"✅ Activity created with ID: {activity.id}")

# Check if activity appears in work's aktivitas relation
print("\n4. CHECKING ACTIVITY IN WORK OBJECT")
print("=" * 80)
work_fresh = Pekerjaan.objects.get(id=work.id)
activities_in_work = work_fresh.aktivitas.all()
print(f"Activities linked to work: {activities_in_work.count()}")
for act in activities_in_work:
    print(f"  - {act.id}: {act.nama}")

# Test serialization
print("\n5. TESTING SERIALIZATION (WHAT API RETURNS)")
print("=" * 80)
project_fresh = Proyek.objects.prefetch_related('pekerjaan__aktivitas__bukti').get(id=project.id)
serializer = ProyekSerializer(project_fresh)
response_data = serializer.data

print(f"Number of works in serialized response: {len(response_data.get('pekerjaan', []))}")
for work_data in response_data.get('pekerjaan', []):
    print(f"\nWork: {work_data['id']} - {work_data['nama']}")
    print(f"  Activities in response: {len(work_data.get('aktivitas', []))}")
    for activity_data in work_data.get('aktivitas', []):
        print(f"    - {activity_data['id']}: {activity_data['nama']}")

# Test the direct queryset
print("\n6. TESTING QUERYSET DIRECTLY (RAW DATABASE)")
print("=" * 80)
print(f"Activities.objects.filter(pekerjaan=work).count(): {Aktivitas.objects.filter(pekerjaan=work).count()}")
print(f"work.aktivitas.all().count(): {work.aktivitas.all().count()}")

# Check if there are any issues with prefetch
print("\n7. CHECKING PREFETCH_RELATED")
print("=" * 80)
project_with_prefetch = Proyek.objects.prefetch_related('pekerjaan__aktivitas__bukti').get(id=project.id)
for pekerjaan in project_with_prefetch.pekerjaan.all():
    print(f"Work {pekerjaan.id}: {pekerjaan.aktivitas.all().count()} activities")
    for aktiv in pekerjaan.aktivitas.all():
        print(f"  - {aktiv.id}: {aktiv.nama} (pekerjaan_id: {aktiv.pekerjaan_id})")

print("\n" + "=" * 80)
print("TEST COMPLETE")
print("=" * 80)
