# 🧪 Quick Test Guide - After Fix

## ✅ Testing Steps

### 1️⃣ Clear Browser Cache
**IMPORTANT:** Lakukan ini dulu!

**Windows/Linux:**
```
Tekan: Ctrl + Shift + R
```

**Mac:**
```
Tekan: Cmd + Shift + R
```

Atau manual:
- Chrome: Ctrl+Shift+Delete → Clear browsing data
- Firefox: Ctrl+Shift+Delete → Clear recent history

---

### 2️⃣ Open Browser Console

**Cara buka:**
```
Tekan: F12
atau
Klik kanan → Inspect → Console tab
```

**Keep console open** selama testing untuk monitor logs.

---

### 3️⃣ Start Django Server

```bash
cd backend
python manage.py runserver 0.0.0.0:8000
```

**Wait for:**
```
System check identified no issues (0 silenced).
Starting development server at http://0.0.0.0:8000/
Quit the server with CTRL-BREAK.
```

---

### 4️⃣ Login to Application

**Navigate to:**
```
http://10.24.80.141:8000/
```

**Login** dengan credentials yang sudah ada.

---

### 5️⃣ Test Project Detail Page

#### A. Navigate to Projects
```
Click: Projects menu
atau
URL: http://10.24.80.141:8000/projects
```

#### B. Click on Any Project
```
Click salah satu project card
```

#### C. Check Console Logs

**Expected Logs (SUCCESS ✅):**
```
Django passed PROJECT_ID: abc123xyz
Type of PROJECT_ID: string
✅ PROJECT_ID set successfully: abc123xyz
Loading project with ID: abc123xyz
```

**If you see this (FAIL ❌):**
```
Django passed PROJECT_ID: 
WARNING: PROJECT_ID is empty!
PROJECT_ID not found. window.PROJECT_ID = undefined
```

---

### 6️⃣ Verify Page Content

**Should see:**
- ✅ Project name di header
- ✅ Project status badge
- ✅ Project information (deskripsi, tanggal, pelaksana, supervisor)
- ✅ Progress percentage
- ✅ Daftar Pekerjaan
- ✅ Gantt Chart (jika ada pekerjaan dengan tanggal)
- ✅ No error toast

**Should NOT see:**
- ❌ "ID proyek tidak valid" toast
- ❌ "Gagal memuat data" toast
- ❌ Red error message
- ❌ Loading spinners stuck

---

### 7️⃣ Test Gantt Chart (If Available)

**Prerequisites:**
Project harus punya minimal 1 pekerjaan dengan tanggal.

**Check:**
- ✅ Gantt chart card visible (not hidden)
- ✅ Canvas element rendered
- ✅ Horizontal bars showing
- ✅ Timeline labels visible
- ✅ Colors applied
- ✅ No console errors

**If no gantt chart:**
- Add pekerjaan dengan tanggal mulai & selesai
- Refresh page
- Chart should appear

---

### 8️⃣ Test CRUD Operations

#### Create Work:
```
1. Click "Tambah Pekerjaan"
2. Fill form
3. Submit
4. Should reload and show new work
```

#### Edit Work:
```
1. Click edit icon on work card
2. Modify data
3. Save
4. Should update immediately
```

#### Delete Work:
```
1. Click delete icon
2. Confirm
3. Work should be removed
```

#### Add Activity:
```
1. Click "Tambah Aktivitas" on work card
2. Fill form
3. Submit
4. Activity should appear in list
```

---

## 📊 Console Debugging

### Check Variables Manually

**In browser console, type:**
```javascript
// Check if PROJECT_ID is set
PROJECT_ID

// Check if projectId variable exists
projectId

// Check window object
window.PROJECT_ID

// Check page element
document.getElementById('project-detail-page')
```

**Expected Results:**
```javascript
PROJECT_ID
// "abc123xyz"

window.PROJECT_ID
// "abc123xyz"

projectId
// May show error (it's in function scope) - that's OK
```

---

## 🐛 Common Issues & Solutions

### Issue 1: Still Shows "ID proyek tidak valid"

**Check Console Logs:**
```
If says: "Django passed PROJECT_ID: [empty]"
```

**Solution:**
1. Check Django server logs
2. Verify URL has project ID: `/proyek/abc123`
3. Add debug print in view:
```python
# backend/api/views.py
def project_detail_view(request, project_id):
    print(f"DEBUG: project_id = {project_id}")
    return render(request, 'project_detail.html', {'project_id': project_id})
```

---

### Issue 2: Console Shows Nothing

**Possible causes:**
1. Console not open when page loaded
2. Browser cached old version
3. JavaScript file not loaded

**Solutions:**
1. Refresh with console open
2. Hard refresh (Ctrl+Shift+R)
3. Check Network tab → JS files loaded?

---

### Issue 3: PROJECT_ID Undefined

**Check in console:**
```javascript
typeof PROJECT_ID
// Should be "string", not "undefined"
```

**If undefined:**
1. View source (Ctrl+U)
2. Search for "PROJECT_ID"
3. Verify inline script exists:
```html
<script>
  const PROJECT_ID = "actual_id_here";
</script>
```

**If not found:**
- Template not updated
- Django not rendering template correctly

---

### Issue 4: JavaScript File Not Loading

**Check Network Tab:**
```
F12 → Network → Filter: JS
Look for: project_detail.js
Status should be: 200
```

**If 404:**
```bash
# Collect static files
cd backend
python manage.py collectstatic
```

**If 304 (Cached):**
```
Hard refresh: Ctrl+Shift+R
or
Disable cache in DevTools: F12 → Network → Disable cache (checkbox)
```

---

## ✅ Success Criteria

### All these should pass:

- [x] No "ID proyek tidak valid" error
- [x] Console shows "✅ PROJECT_ID set successfully"
- [x] Console shows "Loading project with ID: [id]"
- [x] Project information displays
- [x] Works list shows
- [x] Gantt chart renders (if data exists)
- [x] Can add new work
- [x] Can edit work
- [x] Can delete work
- [x] Can add activity
- [x] Progress updates correctly
- [x] No console errors
- [x] No network errors (check Network tab)

---

## 🎯 Quick Smoke Test

**30-second test:**

1. ✅ Open page → No error toast
2. ✅ See project info → Data loaded
3. ✅ Click "Tambah Pekerjaan" → Modal opens
4. ✅ Close modal → Works
5. ✅ Check console → No red errors

**If all pass → System working! 🎉**

---

## 📸 Screenshot Checklist

**Take screenshots if issue persists:**

1. **Browser Console** - Full logs
2. **Network Tab** - API requests
3. **Django Server Logs** - Terminal output
4. **Page View Source** (Ctrl+U) - Search for PROJECT_ID
5. **Error Message** - Full error text

Share screenshots untuk further debugging.

---

## 🔄 If Still Failing

### Last Resort: Alternative Method

**Edit:** `backend/api/templates/project_detail.html`

**Add data attribute:**
```html
<div id="project-detail-page" 
     class="min-h-screen bg-gray-50 pb-20"
     data-project-id="{{ project_id }}">
```

**Edit:** `backend/api/static/js/project_detail.js`

**Get ID from element:**
```javascript
async function loadProjectData() {
  const pageEl = document.getElementById('project-detail-page');
  const projectId = pageEl ? pageEl.dataset.projectId : "";
  
  if (!projectId) {
    showToast("ID proyek tidak valid", "error");
    console.error("No project ID in data attribute");
    return;
  }
  
  console.log("Got project ID from data attr:", projectId);
  // ... rest
}
```

This method is **100% reliable** karena:
- DOM always loads before JavaScript executes
- Data attributes always available
- No timing issues

---

## 📞 Need Help?

**Provide this info:**

1. Console logs (full output)
2. Network tab (filter: Fetch/XHR)
3. Django server logs
4. Browser & version
5. URL you're accessing
6. Screenshot of error

---

**Good luck! 🚀**

Jika semua test pass, aplikasi sudah fully working dan siap production! 🎉
