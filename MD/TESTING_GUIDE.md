# 🧪 Testing Guide - ProManage

Panduan lengkap untuk testing aplikasi ProManage setelah implementasi perubahan.

---

## 📋 Pre-Test Checklist

Sebelum mulai testing, pastikan:

- [ ] Django server running: `python manage.py runserver 0.0.0.0:8000`
- [ ] Database migrations applied: `python manage.py migrate`
- [ ] Static files accessible
- [ ] Browser DevTools terbuka (F12) untuk monitoring
- [ ] IP address sesuai dengan `ALLOWED_HOSTS`

---

## 🔧 1. Backend API Testing

### A. Test dengan Python Script

Cara paling mudah untuk test API endpoints:

```bash
cd backend
python test_api_charts.py
```

**Expected Output:**
```
====================================
  TEST API ENDPOINTS - GRAFIK & TIMELINE
  ProManage Django Backend
====================================

============================================================
  LOGIN
============================================================
Email: user@example.com
Password: ******
✅ Login berhasil!
User: Nama User

============================================================
  TEST: Dashboard Stats
============================================================
Status Code: 200
✅ Dashboard stats berhasil diambil!

📊 Summary:
  - Total Projects: 5
  - Total Works: 15
  - Total Activities: 45

📈 Activities Progress: 67.5%
  - Done: 30
  - Total: 45

📋 Status Distribution:
  - Aktif: 3
  - Selesai: 1
  - Tertunda: 1

============================================================
  TEST: Timeline untuk Project ID: abc123
============================================================
Status Code: 200
✅ Timeline berhasil diambil!

📅 Project: Sistem Informasi Perpustakaan
   Project ID: abc123

📊 Timeline Data (3 pekerjaan):
  🔹 Analisis Kebutuhan
     Tanggal: 2024-01-01 s/d 2024-01-15
     Pelaksana: Tim A
     Lokasi: Lab Komputer
     Progress: 100%
```

**Checklist:**
- [ ] Login successful
- [ ] Token generated
- [ ] Dashboard stats returned correct structure
- [ ] Timeline data returned for project
- [ ] All JSON responses valid
- [ ] No error messages in output

---

### B. Manual API Testing dengan cURL

#### 1. Test Login

```bash
curl -X POST http://10.24.80.141:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@example.com\",\"password\":\"yourpassword\"}"
```

**Expected Response:**
```json
{
  "success": true,
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": "...",
    "email": "user@example.com",
    "nama": "User Name",
    "nim": "..."
  }
}
```

**Checklist:**
- [ ] `success: true`
- [ ] `token` field present
- [ ] `user` object contains expected fields
- [ ] HTTP Status 200

---

#### 2. Test Dashboard Stats

```bash
curl -X GET http://10.24.80.141:8000/api/proyek/dashboard_stats/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**Expected Response Structure:**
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
  "project_breakdown": [...]
}
```

**Checklist:**
- [ ] All summary fields present
- [ ] Status distribution makes sense
- [ ] Progress percentage calculated correctly
- [ ] HTTP Status 200

---

#### 3. Test Timeline Endpoint

```bash
curl -X GET http://10.24.80.141:8000/api/proyek/PROJECT_ID/timeline/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**Expected Response:**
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
    }
  ]
}
```

**Checklist:**
- [ ] `project_id` matches request
- [ ] `project_name` is correct
- [ ] `timeline` array present
- [ ] All timeline items have required fields
- [ ] Dates in ISO format
- [ ] Progress is numeric
- [ ] HTTP Status 200

---

### C. Test Other Endpoints

#### Project List
```bash
curl -X GET http://10.24.80.141:8000/api/proyek/ \
  -H "Authorization: Bearer TOKEN"
```

#### Project Detail
```bash
curl -X GET http://10.24.80.141:8000/api/proyek/PROJECT_ID/ \
  -H "Authorization: Bearer TOKEN"
```

#### Summary Stats
```bash
curl -X GET http://10.24.80.141:8000/api/proyek/ringkasan/ \
  -H "Authorization: Bearer TOKEN"
```

---

## 🌐 2. Web Interface Testing

### A. JavaScript Files Loading

**Test Steps:**
1. Open browser to `http://10.24.80.141:8000/`
2. Open DevTools (F12) → Network tab
3. Filter by "JS"
4. Refresh page (Ctrl+R)

**Checklist:**
- [ ] `base.js` loads (Status 200)
- [ ] `header.js` loads (Status 200)
- [ ] `login_modal.js` loads (Status 200)
- [ ] Chart.js CDN loads (Status 200)
- [ ] No 404 errors for JavaScript files
- [ ] Console shows no errors

---

### B. Home Page Testing

**URL:** `http://10.24.80.141:8000/`

**Checklist:**
- [ ] Page loads without errors
- [ ] Header navigation visible
- [ ] Login modal appears when clicking login
- [ ] No JavaScript errors in console
- [ ] All icons render correctly (Lucide icons)

---

### C. Projects Page Testing

**URL:** `http://10.24.80.141:8000/projects`

**Test Steps:**
1. Login dengan credentials yang valid
2. Navigate ke Projects page

**Checklist:**
- [ ] Project list displays
- [ ] "Tambah Proyek" button works
- [ ] Can create new project
- [ ] Project cards show correct information
- [ ] "Statistik" button exists (for dashboard charts)
- [ ] No JavaScript errors in console

---

### D. Project Detail & Gantt Chart Testing

**URL:** `http://10.24.80.141:8000/project/{project_id}`

**Test Steps:**
1. Click on a project from projects list
2. Wait for page to load
3. Scroll to see all sections

**Visual Checklist:**
- [ ] Project information displays correctly
- [ ] Progress percentage shows
- [ ] "Daftar Pekerjaan" section visible
- [ ] Gantt Chart section appears (if works exist)
- [ ] Canvas element renders
- [ ] Chart displays timeline bars
- [ ] Export buttons (PDF, Excel) visible

**Functional Tests:**

#### Test 1: Gantt Chart Visibility
- **If NO works exist**: Gantt card should be HIDDEN
- **If works exist**: Gantt card should be VISIBLE
- [ ] Behavior is correct based on data

#### Test 2: Gantt Chart Rendering
**Prerequisites:** Project must have at least 1 work with dates

1. Open browser console
2. Look for Chart.js initialization logs
3. Verify canvas element has content

**Console Checklist:**
- [ ] No error messages
- [ ] Chart.js loaded successfully
- [ ] `renderGanttChart()` executed without errors

#### Test 3: Timeline Data
Check if timeline matches work dates:

1. Note work dates from "Daftar Pekerjaan" section
2. Compare with gantt chart bars
3. Verify dates align correctly

**Checklist:**
- [ ] Each work appears as a bar
- [ ] Bar length matches duration
- [ ] Bar position matches start date
- [ ] Progress percentage shown
- [ ] Colors are visible

#### Test 4: Add New Work
1. Click "Tambah Pekerjaan" button
2. Fill in form with dates
3. Submit
4. Watch gantt chart update

**Checklist:**
- [ ] Modal opens correctly
- [ ] Form validation works
- [ ] Work added successfully
- [ ] Gantt chart updates automatically
- [ ] New bar appears for new work

---

### E. Dashboard Charts Testing

**URL:** `http://10.24.80.141:8000/projects`

**Test Steps:**
1. Click "Statistik" button on Projects page
2. Dashboard modal/section should appear

**Expected Charts:**
1. **Status Distribution** (Pie/Doughnut chart)
   - Shows: Aktif, Selesai, Tertunda
   
2. **Works per Project** (Bar chart)
   - Shows: Project names vs work count
   
3. **Activities Progress** (Line/Bar chart)
   - Shows: Overall completion percentage

**Checklist:**
- [ ] Dashboard modal/panel opens
- [ ] All 3 charts render
- [ ] Charts have correct data
- [ ] Colors are visible and distinct
- [ ] Labels are readable
- [ ] Legends show correctly
- [ ] No console errors

---

### F. Work Detail Page Testing

**URL:** `http://10.24.80.141:8000/work/{work_id}`

**Checklist:**
- [ ] Page loads without errors
- [ ] Work information displays
- [ ] Activities list shows
- [ ] Can add new activities
- [ ] Can mark activities as done
- [ ] Can upload evidence
- [ ] `work_detail.js` loads correctly

---

### G. Profile Page Testing

**URL:** `http://10.24.80.141:8000/profile`

**Checklist:**
- [ ] User information displays
- [ ] Can update profile
- [ ] Can upload profile picture
- [ ] `profile.js` loads correctly
- [ ] Form submission works

---

### H. Task Report Page Testing

**URL:** `http://10.24.80.141:8000/task-report`

**Checklist:**
- [ ] Page loads without errors
- [ ] Submission categories display
- [ ] Can filter by category
- [ ] `task_report.js` loads correctly

---

## 📱 3. Flutter Integration Testing

### Prerequisites:
- [ ] Flutter app configured dengan base URL
- [ ] Service classes implemented
- [ ] Widget classes created

### A. API Connectivity Test

```dart
// Test in Flutter app
void testApiConnection() async {
  final response = await http.get(
    Uri.parse('http://10.24.80.141:8000/api/proyek/dashboard_stats/'),
    headers: {
      'Authorization': 'Bearer $token',
    },
  );
  
  print('Status: ${response.statusCode}');
  print('Body: ${response.body}');
}
```

**Checklist:**
- [ ] Status code is 200
- [ ] Response body is valid JSON
- [ ] No CORS errors
- [ ] No connection errors

---

### B. Timeline Data Test

```dart
void testTimeline() async {
  final timelineService = TimelineService();
  final data = await timelineService.getProjectTimeline(token, projectId);
  
  print('Project: ${data['project_name']}');
  print('Timeline items: ${data['timeline'].length}');
}
```

**Checklist:**
- [ ] Data fetched successfully
- [ ] Timeline array not empty
- [ ] All required fields present
- [ ] Dates parsed correctly

---

### C. Gantt Chart Widget Test

```dart
// In Flutter app
CustomGanttChart(
  items: timelineData.map((item) => TimelineItem.fromJson(item)).toList(),
)
```

**Visual Checklist:**
- [ ] Widget renders without errors
- [ ] Bars display correctly
- [ ] Dates align properly
- [ ] Progress percentages show
- [ ] Scrollable if needed
- [ ] Colors are distinct

---

## 🐛 4. Error Scenarios Testing

### A. API Error Handling

#### Test 1: Invalid Token
```bash
curl -X GET http://10.24.80.141:8000/api/proyek/dashboard_stats/ \
  -H "Authorization: Bearer INVALID_TOKEN"
```

**Expected:**
- HTTP Status: 401 Unauthorized
- Error message in response

#### Test 2: Expired Token
**Expected:**
- HTTP Status: 401
- Appropriate error message

#### Test 3: Missing Authorization Header
```bash
curl -X GET http://10.24.80.141:8000/api/proyek/dashboard_stats/
```

**Expected:**
- HTTP Status: 401
- Authentication error

---

### B. Frontend Error Handling

#### Test 1: No Internet Connection
1. Disconnect internet
2. Try to load page
3. Try to fetch data

**Expected:**
- Graceful error message
- No application crash
- Retry option available

#### Test 2: Invalid Project ID
Navigate to: `http://10.24.80.141:8000/project/invalid_id`

**Expected:**
- 404 error or redirect
- User-friendly error message
- No console errors

---

## 📊 5. Performance Testing

### A. Page Load Time

**Test with DevTools:**
1. Open DevTools → Network tab
2. Enable "Disable cache"
3. Reload page (Ctrl+Shift+R)
4. Check "Load" time at bottom

**Acceptable Times:**
- Home page: < 2 seconds
- Projects page: < 3 seconds
- Project detail: < 3 seconds
- Charts rendering: < 1 second

---

### B. Chart Rendering Performance

**Test Steps:**
1. Create project with 10+ works
2. Open project detail page
3. Measure gantt chart render time

**Checklist:**
- [ ] Chart renders smoothly
- [ ] No lag or freeze
- [ ] Animation is smooth
- [ ] No memory leaks (check DevTools Memory tab)

---

## ✅ Final Acceptance Tests

### Critical Path Test

1. **Register** new user → Should succeed
2. **Login** with credentials → Should get token
3. **Create** new project → Should appear in list
4. **Add** 3 works with dates → Should save
5. **View** project detail → Gantt chart should show
6. **Add** activities to works → Should update progress
7. **Mark** activities done → Progress should increase
8. **Export** PDF → Should download
9. **Export** Excel → Should download

**Checklist:**
- [ ] All steps completed successfully
- [ ] No errors in any step
- [ ] Data persists after page refresh
- [ ] Charts update correctly

---

## 🔍 Browser Compatibility

Test pada browsers:
- [ ] Google Chrome (latest)
- [ ] Mozilla Firefox (latest)
- [ ] Microsoft Edge (latest)
- [ ] Safari (if on Mac)

**Checklist per browser:**
- [ ] Page loads correctly
- [ ] JavaScript works
- [ ] Charts render
- [ ] No console errors
- [ ] Responsive design works

---

## 📝 Test Report Template

```markdown
# Test Report - ProManage

**Tester:** [Your Name]
**Date:** [Date]
**Environment:** 
- OS: Windows
- Browser: Chrome v120
- Django: Running on 10.24.80.141:8000

## Results Summary

| Test Category | Passed | Failed | Notes |
|---------------|--------|--------|-------|
| Backend API   | 10/10  | 0/10   | All endpoints working |
| Web Interface | 8/10   | 2/10   | Export buttons issue |
| Gantt Chart   | 5/5    | 0/5    | Renders correctly |
| Flutter API   | 7/8    | 1/8    | CORS issue on one endpoint |

## Issues Found

### Issue #1: Export Button Not Working
- **Severity:** Medium
- **Steps to Reproduce:** Click PDF export button
- **Expected:** File downloads
- **Actual:** Nothing happens
- **Console Error:** [Error message]

### Issue #2: [Description]
...

## Recommendations
- [List of improvements or fixes needed]

## Conclusion
Overall Status: ✅ PASS / ❌ FAIL
Ready for Production: YES / NO
```

---

## 🚀 Ready for Production?

**Before deploying to production, ensure:**

- [ ] All critical tests pass
- [ ] No console errors on any page
- [ ] All API endpoints return correct data
- [ ] Charts render correctly with real data
- [ ] Export functionality works
- [ ] Mobile responsive (test on phone)
- [ ] Performance is acceptable
- [ ] Security checks passed
- [ ] Database backups configured
- [ ] Error logging setup

---

**Happy Testing! 🎉**

Jika menemukan issues, document dengan detail dan refer ke CHANGELOG.md untuk context tentang perubahan yang sudah dilakukan.
