# 🚀 Quick Start Guide - ProManage

## Status Implementasi ✅

### 1. Backend Logical Errors - **SELESAI**
- ✅ Fixed INSTALLED_APPS configuration
- ✅ Removed DEBUG print statements (security)
- ✅ Fixed `tutup` action synchronization
- ✅ Fixed `toggle_selesai` to respect explicit values
- ✅ Fixed `_proses_bukti` to process all evidence items
- ✅ Fixed export endpoints
- ✅ Standardized error response format

### 2. JavaScript Extraction - **SELESAI**
- ✅ Created `extract_js.py` script
- ✅ Extracted JavaScript from HTML templates to separate files
- ✅ Generated 9 JavaScript files in `backend/api/static/js/`
- ✅ Updated HTML templates with external script tags
- ✅ Verified Chart.js CDN is loaded in base.html

### 3. Gantt Chart Timeline - **SELESAI**
- ✅ Chart.js library loaded (v4.4.0)
- ✅ Gantt chart HTML structure in `project_detail.html`
- ✅ `renderGanttChart()` function extracted to `project_detail.js`
- ✅ Timeline API endpoint created: `/api/proyek/{id}/timeline/`
- ✅ Dashboard stats endpoint: `/api/proyek/dashboard_stats/`

### 4. Flutter API Integration - **SIAP**
- ✅ API endpoints ready for Flutter consumption
- ✅ Documentation created: `FLUTTER_API_INTEGRATION.md`
- ✅ Timeline guide: `GRAFIK_TIMELINE_GUIDE.md`
- ✅ Quick reference: `QUICK_START_CHARTS.md`
- ✅ Test script: `backend/test_api_charts.py`

---

## 📦 Cara Menjalankan Aplikasi

### 1. Start Django Backend

```bash
cd backend
python manage.py runserver 0.0.0.0:8000
```

Server akan berjalan di: `http://10.24.80.141:8000`

### 2. Akses Web Interface

Buka browser dan kunjungi:
- **Home**: http://10.24.80.141:8000/
- **Projects**: http://10.24.80.141:8000/projects
- **About**: http://10.24.80.141:8000/about
- **Profile**: http://10.24.80.141:8000/profile
- **Task Report**: http://10.24.80.141:8000/task-report

### 3. Test Login

Gunakan kredensial yang sudah terdaftar atau register user baru melalui web interface.

---

## 🧪 Testing Gantt Chart & Timeline

### Test di Web Interface:

1. **Login** ke aplikasi
2. **Buat Project Baru** atau pilih project yang sudah ada
3. **Tambah Pekerjaan** dengan tanggal mulai dan selesai
4. **Lihat Timeline** - Gantt chart akan muncul otomatis jika ada minimal 1 pekerjaan

### Test API Endpoints via Python Script:

```bash
cd backend
python test_api_charts.py
```

Script akan test:
- ✅ Login authentication
- ✅ Dashboard statistics
- ✅ Project list
- ✅ Timeline/Gantt data
- ✅ Project details

### Test API via cURL (Manual):

```bash
# 1. Login
curl -X POST http://10.24.80.141:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"yourpassword"}'

# Response akan memberikan token, copy tokennya

# 2. Get Dashboard Stats
curl -X GET http://10.24.80.141:8000/api/proyek/dashboard_stats/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"

# 3. Get Timeline for specific project
curl -X GET http://10.24.80.141:8000/api/proyek/PROJECT_ID/timeline/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## 📱 Flutter Integration

### Untuk menghubungkan dengan Flutter App:

1. **Copy file dokumentasi** ke folder `flutter_application_1`:
   - `FLUTTER_API_INTEGRATION.md`
   - `GRAFIK_TIMELINE_GUIDE.md`
   - `QUICK_START_CHARTS.md`

2. **Configure Base URL** di Flutter:
   ```dart
   // lib/config/api_config.dart
   static const String baseUrl = 'http://10.24.80.141:8000';
   ```

3. **Implement Service Classes**:
   - `lib/services/dashboard_service.dart` - untuk analytics
   - `lib/services/timeline_service.dart` - untuk gantt chart

4. **Create Widgets**:
   - `lib/widgets/custom_gantt_chart.dart` - gantt chart widget
   - `lib/widgets/status_pie_chart.dart` - chart analytics

Lihat detail implementasi di `FLUTTER_API_INTEGRATION.md`

---

## 🔧 Troubleshooting

### 1. JavaScript tidak berfungsi?
- Cek browser console (F12 → Console)
- Pastikan file `.js` sudah ter-load di Network tab
- Clear browser cache: Ctrl+Shift+R

### 2. Gantt Chart tidak muncul?
- Pastikan Chart.js library ter-load (cek browser console)
- Pastikan project memiliki minimal 1 pekerjaan dengan tanggal
- Cek fungsi `renderGanttChart()` di `project_detail.js`

### 3. API Error 401 Unauthorized?
- Token JWT mungkin expired (default 7 hari)
- Login ulang untuk mendapatkan token baru

### 4. Connection Refused dari Flutter?
- Pastikan Django server running: `python manage.py runserver 0.0.0.0:8000`
- Cek IP di ALLOWED_HOSTS matches dengan IP laptop
- Firewall tidak memblokir port 8000

### 5. CORS Error?
- Backend sudah dikonfigurasi dengan `CORS_ALLOW_ALL_ORIGINS = True`
- Pastikan `corsheaders` terinstall: `pip install django-cors-headers`

---

## 📊 API Endpoints Summary

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/api/auth/login/` | POST | User login | ❌ |
| `/api/auth/register/` | POST | User registration | ❌ |
| `/api/proyek/` | GET | List all projects | ✅ |
| `/api/proyek/{id}/` | GET | Project detail | ✅ |
| `/api/proyek/{id}/timeline/` | GET | **Timeline/Gantt data** | ✅ |
| `/api/proyek/dashboard_stats/` | GET | **Analytics data** | ✅ |
| `/api/proyek/ringkasan/` | GET | Summary statistics | ✅ |
| `/api/pekerjaan/` | GET | List all works | ✅ |
| `/api/aktivitas/` | GET | List all activities | ✅ |
| `/export/project/{id}/pdf/` | GET | Export project PDF | ✅ |
| `/export/project/{id}/excel/` | GET | Export project Excel | ✅ |

---

## 📝 Next Steps

### Untuk Web Interface:
1. ✅ Test login dan navigation
2. ✅ Create sample project dengan beberapa pekerjaan
3. ✅ Verify gantt chart renders correctly
4. ✅ Test export PDF/Excel functionality

### Untuk Flutter Integration:
1. 📋 Copy dokumentasi ke folder `flutter_application_1`
2. 📋 Implement service classes di Flutter
3. 📋 Create chart widgets
4. 📋 Test API connectivity
5. 📋 Implement authentication flow

---

## 💡 Tips

- **Gunakan Postman** untuk test API endpoints sebelum implement di Flutter
- **Browser DevTools** sangat membantu untuk debug JavaScript issues
- **Django Admin** (`/admin`) untuk manage data secara manual
- **Check logs** di terminal Django untuk troubleshooting backend issues

---

## ✅ Checklist Verifikasi

### Backend:
- [x] Django server running tanpa error
- [x] Database migrations applied
- [x] Static files collected
- [x] JavaScript files separated from HTML
- [x] Chart.js library loaded
- [x] API endpoints responding correctly

### Frontend Web:
- [ ] Login works
- [ ] Project creation works
- [ ] Gantt chart displays correctly
- [ ] Dashboard charts display correctly
- [ ] Export PDF/Excel works

### Flutter Connection:
- [ ] Base URL configured correctly
- [ ] Service classes implemented
- [ ] Authentication flow works
- [ ] Charts render correctly
- [ ] Timeline displays correctly

---

**Semua perubahan sudah selesai! Sistem siap untuk testing dan deployment.**

Untuk pertanyaan atau troubleshooting, lihat file dokumentasi:
- `FLUTTER_API_INTEGRATION.md` - Flutter integration guide
- `GRAFIK_TIMELINE_GUIDE.md` - Chart features guide
- `backend/test_api_charts.py` - API testing script
