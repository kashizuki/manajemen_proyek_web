# Quick Start - Grafik & Timeline ProManage

## 🚀 Cara Cepat Menjalankan

### 1. Jalankan Django Backend
```bash
cd backend
python manage.py runserver 0.0.0.0:8000
```

### 2. Buka Browser
```
http://localhost:8000
```

### 3. Login & Lihat Grafik

**Dashboard Charts:**
- Klik "Proyek" di navbar
- Klik tombol "Statistik" 
- Lihat 3 chart analytics

**Gantt Timeline:**
- Klik salah satu project card
- Scroll ke section "Timeline Pekerjaan"
- Lihat gantt chart horizontal

---

## 📊 API Endpoints untuk Flutter

### Base URL
```
http://10.24.80.141:8000/api
```

### 1. Dashboard Stats
```http
GET /proyek/dashboard_stats/
Authorization: Bearer {token}
```

**Response:**
```json
{
  "summary": { "total_projects": 5, "total_works": 15, "total_activities": 45 },
  "portfolio": { "status": { "Aktif": 3, "Selesai": 1 } },
  "activities": { "percent": 67.5, "done": 30, "total": 45 }
}
```

### 2. Project Timeline
```http
GET /proyek/{project_id}/timeline/
Authorization: Bearer {token}
```

**Response:**
```json
{
  "project_name": "My Project",
  "timeline": [
    {
      "nama": "Task 1",
      "tanggal_mulai": "2024-01-01",
      "tanggal_selesai": "2024-01-15",
      "progres": 100
    }
  ]
}
```

---

## 🧪 Test API

### Cara 1: Script Python
```bash
cd backend
python test_api_charts.py
```

### Cara 2: cURL
```bash
# Login dulu
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"pass123"}'

# Copy token dari response, lalu:
curl http://localhost:8000/api/proyek/dashboard_stats/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## 🔗 Integrasi Flutter

### File Penting di flutter_application_1:

1. **lib/config/api_config.dart**
```dart
class ApiConfig {
  static const String baseUrl = 'http://10.24.80.141:8000';
}
```

2. **lib/services/dashboard_service.dart**
```dart
Future<Map> getDashboardStats(String token) async {
  final response = await http.get(
    Uri.parse('${ApiConfig.baseUrl}/api/proyek/dashboard_stats/'),
    headers: {'Authorization': 'Bearer $token'},
  );
  return json.decode(response.body);
}
```

3. **lib/widgets/gantt_chart_widget.dart**
```dart
// Gunakan fl_chart atau custom painter
// Lihat contoh lengkap di FLUTTER_API_INTEGRATION.md
```

---

## ✅ Checklist

Backend Django:
- [x] Chart.js library loaded
- [x] `/api/proyek/dashboard_stats/` endpoint
- [x] `/api/proyek/{id}/timeline/` endpoint
- [x] Gantt chart di project_detail.html
- [x] Dashboard charts di projects.html

Frontend Integration:
- [ ] Copy API docs ke flutter_application_1
- [ ] Buat api_config.dart dengan base URL
- [ ] Implement dashboard_service.dart
- [ ] Implement timeline_service.dart
- [ ] Buat widget gantt chart

---

## 📚 Dokumentasi Lengkap

- **GRAFIK_TIMELINE_GUIDE.md** - Panduan lengkap grafik & timeline
- **FLUTTER_API_INTEGRATION.md** - Integrasi Flutter dengan contoh code
- **test_api_charts.py** - Script test API endpoints

---

## 🐛 Troubleshooting Cepat

**Chart tidak muncul?**
1. Buka browser console (F12)
2. Pastikan tidak ada error JavaScript
3. Hard refresh (Ctrl+Shift+R)

**API 401 Unauthorized?**
- Token expired → Login ulang

**Connection refused dari Flutter?**
- Ganti `localhost` dengan IP laptop
- Cek ALLOWED_HOSTS di settings.py

---

**Happy Coding! 🚀**
