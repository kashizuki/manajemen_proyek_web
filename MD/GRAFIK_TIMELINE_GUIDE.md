# Panduan Grafik Timeline & Chart - ProManage

## 📊 Fitur Grafik yang Tersedia

### 1. **Dashboard Analytics Charts** (Halaman Projects)
Lokasi: `http://localhost:8000/proyek/`

#### Chart yang tersedia:
- **Status Chart (Doughnut)**: Distribusi status proyek (Aktif/Selesai/Tertunda)
- **Workload Chart (Bar)**: Jumlah pekerjaan per proyek
- **Progress Chart (Doughnut with center text)**: Persentase aktivitas selesai

**Cara Mengakses:**
1. Login ke aplikasi
2. Klik tombol **"Statistik"** di halaman Projects
3. Dashboard analytics akan muncul dengan 3 chart

**API Endpoint:**
```
GET /api/proyek/dashboard_stats/
```

### 2. **Gantt Chart Timeline** (Halaman Project Detail)
Lokasi: `http://localhost:8000/proyek/{project_id}/`

#### Menampilkan:
- Timeline horizontal untuk semua pekerjaan dalam 1 proyek
- Bar chart dengan tanggal mulai dan selesai
- Warna gradient merah (brand color ProManage)
- Tooltip menampilkan: Nama pekerjaan, Jadwal, Pelaksana

**Cara Mengakses:**
1. Login ke aplikasi
2. Buka halaman Projects
3. Klik salah satu project card
4. Scroll ke bagian **"Timeline Pekerjaan (Gantt Chart)"**

**API Endpoint:**
```
GET /api/proyek/{project_id}/timeline/
```

---

## 🔧 File-file Penting

### Backend (Django)

1. **views.py** - Controller untuk API endpoints
   - `dashboard_stats()` action → Data untuk analytics charts
   - `timeline()` action → Data untuk gantt chart
   - Lokasi: `backend/api/views.py`

2. **urls.py** - URL routing
   - Lokasi: `backend/api/urls.py`

3. **models.py** - Database models
   - `Proyek`, `Pekerjaan`, `Aktivitas`
   - Lokasi: `backend/api/models.py`

### Frontend (HTML/CSS/JS)

1. **base.html** - Template utama
   - Chart.js CDN sudah dimuat di sini
   - Lokasi: `backend/api/templates/base.html`
   - Baris: `<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>`

2. **projects.html** - Halaman daftar proyek
   - Dashboard analytics dengan 3 chart
   - Lokasi: `backend/api/templates/projects.html`

3. **projects.js** - JavaScript untuk projects page
   - Fungsi `renderDashboardCharts(stats)` → Render 3 chart analytics
   - Fungsi `loadDashboardStats()` → Fetch data dari API
   - Lokasi: `backend/api/static/js/projects.js`

4. **project_detail.html** - Halaman detail proyek
   - Gantt chart timeline
   - Lokasi: `backend/api/templates/project_detail.html`

5. **project_detail.js** - JavaScript untuk project detail
   - Fungsi `renderGanttChart()` → Render gantt chart
   - Lokasi: `backend/api/static/js/project_detail.js`

---

## 🚀 Cara Menjalankan

### 1. Jalankan Django Backend

```bash
cd "C:\Users\Asus\Documents\tugas project management\flutter cadangan manajemen proyek\PROMANAGE\backend"

# Aktifkan virtual environment (jika ada)
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Jalankan migrations (jika belum)
python manage.py migrate

# Jalankan server
python manage.py runserver 0.0.0.0:8000
```

Server akan berjalan di: `http://10.24.80.141:8000` (atau IP laptop Anda)

### 2. Akses dari Browser

1. Buka browser: `http://localhost:8000`
2. Login dengan akun yang sudah terdaftar
3. Navigasi ke halaman Projects
4. Klik tombol **"Statistik"** untuk melihat dashboard charts
5. Klik salah satu project untuk melihat Gantt timeline

### 3. Akses dari Flutter (flutter_application_1)

Lihat file `FLUTTER_API_INTEGRATION.md` untuk panduan lengkap integrasi Flutter.

**Quick Start:**

```dart
// Di flutter_application_1/lib/config/api_config.dart
class ApiConfig {
  static const String baseUrl = 'http://10.24.80.141:8000';  // Ganti dengan IP Anda
  static const String apiBaseUrl = '$baseUrl/api';
}

// Fetch dashboard stats
final response = await http.get(
  Uri.parse('${ApiConfig.apiBaseUrl}/proyek/dashboard_stats/'),
  headers: {'Authorization': 'Bearer $token'},
);

// Fetch timeline
final response = await http.get(
  Uri.parse('${ApiConfig.apiBaseUrl}/proyek/$projectId/timeline/'),
  headers: {'Authorization': 'Bearer $token'},
);
```

---

## 📝 Format Response API

### Dashboard Stats Response

```json
{
  "summary": {
    "total_projects": 5,
    "total_works": 15,
    "total_activities": 45
  },
  "portfolio": {
    "status": {
      "Aktif": 3,
      "Selesai": 1,
      "Tertunda": 1
    },
    "works_per_project": {
      "Project A": 5,
      "Project B": 10
    }
  },
  "activities": {
    "percent": 67.5,
    "done": 30,
    "total": 45
  },
  "project_breakdown": [
    {
      "nama": "Project A",
      "status": "Aktif",
      "progres": 70,
      "total_activities": 10
    }
  ]
}
```

### Timeline Response

```json
{
  "project_id": "abc123",
  "project_name": "Sistem Informasi Perpustakaan",
  "timeline": [
    {
      "id": "work1",
      "nama": "Analisis Kebutuhan",
      "tanggal_mulai": "2024-01-01",
      "tanggal_selesai": "2024-01-15",
      "pelaksana": "Tim A",
      "lokasi": "Lab Komputer",
      "progres": 100
    },
    {
      "id": "work2",
      "nama": "Design Database",
      "tanggal_mulai": "2024-01-10",
      "tanggal_selesai": "2024-01-25",
      "pelaksana": "Tim B",
      "lokasi": "Ruang Meeting",
      "progres": 60
    }
  ]
}
```

---

## 🎨 Kustomisasi Chart

### Mengubah Warna Chart (projects.js)

```javascript
// Status Chart Colors
const gradAktif = statusCtx.createLinearGradient(0, 0, 0, 200);
gradAktif.addColorStop(0, "#34d399"); // emerald-400 - ubah di sini
gradAktif.addColorStop(1, "#059669"); // emerald-600 - ubah di sini

// Gantt Chart Colors (project_detail.js)
const gradGantt = ctx.createLinearGradient(0, 0, ctx.canvas.width || 400, 0);
gradGantt.addColorStop(0, "#b91c1c"); // red-700 - ubah di sini
gradGantt.addColorStop(1, "#ef4444"); // red-500 - ubah di sini
```

### Mengubah Ukuran Chart

**projects.html:**
```html
<!-- Ubah height canvas -->
<div class="flex-1 flex items-center justify-center" style="height: 300px;">
  <canvas id="statusChart"></canvas>
</div>
```

**project_detail.html:**
```html
<!-- Ubah height container -->
<div class="h-[350px] relative">  <!-- Dari 250px ke 350px -->
  <canvas id="ganttChart"></canvas>
</div>
```

---

## 🐛 Troubleshooting

### Chart tidak muncul

**Penyebab 1:** Chart.js belum dimuat
- **Solusi:** Pastikan ada `<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>` di `base.html`
- Cek di browser console (F12) apakah ada error `Chart is not defined`

**Penyebab 2:** Tidak ada data
- **Solusi:** Buat minimal 1 proyek dengan pekerjaan dan aktivitas
- Gantt chart hanya muncul jika proyek punya minimal 1 pekerjaan dengan tanggal valid

**Penyebab 3:** JavaScript error
- **Solusi:** Buka browser console (F12) dan cek error
- Refresh halaman dengan Ctrl+Shift+R (hard refresh)

### Gantt Chart kosong

**Checklist:**
1. ✅ Proyek memiliki minimal 1 pekerjaan?
2. ✅ Pekerjaan memiliki `tanggal_mulai` dan `tanggal_selesai` yang valid?
3. ✅ API `/api/proyek/{id}/timeline/` mengembalikan data?

**Testing API:**
```bash
# Cek data timeline dari terminal
curl -X GET http://localhost:8000/api/proyek/PROJECT_ID_HERE/timeline/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Dashboard Stats tidak muncul

- Klik tombol **"Statistik"** terlebih dahulu
- Pastikan ada minimal 1 proyek yang sudah dibuat
- Cek browser console untuk error

---

## 📱 Koneksi ke Flutter App

### Langkah-langkah Integrasi:

1. **Copy file dokumentasi** `FLUTTER_API_INTEGRATION.md` ke folder `flutter_application_1`

2. **Pastikan Django backend berjalan** di `http://IP_LAPTOP:8000`

3. **Di Flutter app**, buat file konfigurasi:
   ```
   flutter_application_1/
   ├── lib/
   │   ├── config/
   │   │   └── api_config.dart        # Base URL config
   │   ├── services/
   │   │   ├── dashboard_service.dart # Service untuk fetch stats
   │   │   └── timeline_service.dart  # Service untuk fetch timeline
   │   ├── models/
   │   │   └── timeline_item.dart     # Model untuk timeline data
   │   └── widgets/
   │       └── custom_gantt_chart.dart # Widget gantt chart
   ```

4. **Install dependencies** di `pubspec.yaml`:
   ```yaml
   dependencies:
     http: ^1.1.0
     fl_chart: ^0.65.0
     intl: ^0.18.1
   ```

5. **Test koneksi**:
   ```dart
   // Test endpoint dari Flutter
   final response = await http.get(
     Uri.parse('http://10.24.80.141:8000/api/proyek/dashboard_stats/'),
     headers: {'Authorization': 'Bearer YOUR_TOKEN'},
   );
   print(response.body);
   ```

---

## ✅ Checklist Status

- [x] Chart.js library dimuat di base.html
- [x] Dashboard stats API endpoint tersedia (`/api/proyek/dashboard_stats/`)
- [x] Timeline API endpoint tersedia (`/api/proyek/{id}/timeline/`)
- [x] Gantt chart function di project_detail.js
- [x] Dashboard charts function di projects.js
- [x] Fix field names (tanggal_mulai/tanggal_selesai bukan start_date/end_date)
- [x] Dokumentasi Flutter integration tersedia
- [x] CORS sudah dikonfigurasi untuk Flutter app

---

## 📞 Bantuan

Jika ada masalah:
1. Cek browser console (F12) untuk error JavaScript
2. Cek Django server logs untuk error backend
3. Test API endpoint dengan Postman/curl
4. Pastikan token JWT masih valid (tidak expired)

**Happy Coding! 🚀**
