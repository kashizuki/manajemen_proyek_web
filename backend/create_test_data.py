"""
Script untuk membuat test data di database Django (Versi Lokalisasi Indonesia)
Run: python manage.py shell < create_test_data.py
"""

from api.models import User, Proyek, Pekerjaan, Aktivitas
from datetime import date, timedelta

print("Membuat data pengujian...")

# Buat user pengujian
user, created = User.objects.get_or_create(
    email='test@promanage.com',
    defaults={
        'nim': 'TEST001',
        'nama': 'User Pengujian'
    }
)
if created:
    user.set_password('password123')
    user.save()
    print(f"✓ Berhasil membuat user: {user.email}")
else:
    print(f"✓ User sudah ada: {user.email}")

# Buat proyek pengujian
proyek, created = Proyek.objects.get_or_create(
    nama='Sistem Informasi Perpustakaan',
    user=user,
    defaults={
        'deskripsi': 'Pengembangan sistem manajemen perpustakaan digital untuk kampus',
        'lokasi': 'Kampus Utama',
        'tanggal_mulai': date.today(),
        'tanggal_selesai': date.today() + timedelta(days=180),
        'pelaksana': 'Tim A',
        'pengawas': 'Dr. Ahmad Dahlan',
    }
)
if created:
    print(f"✓ Berhasil membuat proyek: {proyek.nama}")
else:
    print(f"✓ Proyek sudah ada: {proyek.nama}")

# Buat pekerjaan pengujian
pekerjaan, created = Pekerjaan.objects.get_or_create(
    nama='Analisis Sistem',
    proyek=proyek,
    defaults={
        'deskripsi': 'Analisis kebutuhan sistem perpustakaan',
        'lokasi': 'Ruang Lab',
        'tanggal_mulai': date.today(),
        'tanggal_selesai': date.today() + timedelta(days=30),
        'pelaksana': 'Tim Frontend',
        'pengawas': 'Budi Santoso'
    }
)
if created:
    print(f"✓ Berhasil membuat pekerjaan: {pekerjaan.nama}")
else:
    print(f"✓ Pekerjaan sudah ada: {pekerjaan.nama}")

# Buat aktivitas pengujian
aktivitas_data = [
    {
        'nama': 'Interview stakeholder',
        'waktu_pelaksanaan': '2 jam',
        'pelaksana': 'John Doe',
    },
    {
        'nama': 'Membuat use case diagram',
        'waktu_pelaksanaan': '3 jam',
        'pelaksana': 'Jane Smith',
    },
    {
        'nama': 'Review requirements',
        'waktu_pelaksanaan': '1 jam',
        'pelaksana': 'Bob Wilson',
    }
]

for act_data in aktivitas_data:
    aktivitas, created = Aktivitas.objects.get_or_create(
        nama=act_data['nama'],
        pekerjaan=pekerjaan,
        defaults={
            'waktu_pelaksanaan': act_data['waktu_pelaksanaan'],
            'pelaksana': act_data['pelaksana'],
            'selesai': False
        }
    )
    if created:
        print(f"✓ Berhasil membuat aktivitas: {aktivitas.nama}")

print("\n=== Ringkasan Data Pengujian ===")
print(f"User: {user.email} / password123")
print(f"Total Proyek: {Proyek.objects.filter(user=user).count()}")
print(f"Total Pekerjaan: {Pekerjaan.objects.filter(proyek__user=user).count()}")
print(f"Total Aktivitas: {Aktivitas.objects.filter(pekerjaan__proyek__user=user).count()}")
print("\nData pengujian berhasil dibuat!")
