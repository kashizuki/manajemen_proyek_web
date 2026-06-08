# UI Redesign: Kartu Pekerjaan dan Aktivitas Terintegrasi
## Tanggal: 2026-06-05

---

## 📋 Ringkasan Perubahan

Struktur kartu pekerjaan dan aktivitas telah diubah dari layout datar menjadi hierarchical dengan tab interface yang lebih terorganisir.

### Sebelum (Old Layout):
- Header pekerjaan dengan tombol di samping
- Aktivitas ditampilkan dalam list flat di bawah header
- Semua informasi tercampur dalam satu view

### Sesudah (New Layout):
- Header pekerjaan dengan status badge dan tombol aksi
- **3 Tab Utama**:
  1. **AKTIVITAS** - List aktivitas dengan checklist, pelaksana, dan bukti
  2. **STATUS & BUKTI** - Progress bar, statistik bukti, informasi pekerjaan
  3. **AKSI** - Tombol untuk detail, edit, dan hapus

---

## 🎨 Struktur Visual Baru

```
┌─────────────────────────────────────────────────────────┐
│ [Kartu Pekerjaan]                                       │
├─────────────────────────────────────────────────────────┤
│ fdgsdfg                                    [PROSES]     │
│ Kategori: engineering                   [Edit] [Hapus]  │
│ Lokasi: Jl. X | Tgl: 2026-06-05 - 2026-06-30           │
├─────────────────────────────────────────────────────────┤
│ [AKTIVITAS] | [STATUS & BUKTI] | [AKSI]                │
├─────────────────────────────────────────────────────────┤
│ Tab Content:                                            │
│ • fdgdf                  [✓] 2026-06-05 | Pelaksana    │
│ • Belum ada bukti yang diunggah                         │
│ • [Upload] [Edit]                                       │
│                                                          │
│ [+ Tambah Aktivitas]                                    │
└─────────────────────────────────────────────────────────┘
```

---

## 🔧 Perubahan Teknis

### File yang Dimodifikasi:
- `backend/api/static/js/project_detail.js`

### Fungsi yang Diubah:

#### 1. **renderWorks(works)** - Restruktur Penuh
Mengubah markup HTML untuk:
- Header pekerjaan dengan status badge dinamis
- Tab navigation interface
- Tab content containers
- Aktivitas dalam tab "AKTIVITAS"
- Status & statistik dalam tab "STATUS & BUKTI"
- Aksi dalam tab "AKSI"

#### 2. **switchWorkTab(workId, tabName)** - Baru
```javascript
function switchWorkTab(workId, tabName) {
  // Hide semua tab untuk work ini
  // Show tab yang dipilih
  // Update styling (active/inactive)
}
```

#### 3. **deleteWork(workId)** - Baru
```javascript
async function deleteWork(workId) {
  // DELETE request ke /pekerjaan/{workId}/
  // Reload data setelah delete
}
```

---

## 📊 Tab Details

### Tab 1: AKTIVITAS
**Konten:**
- List checkbox untuk toggle status aktivitas
- Nama aktivitas dengan styling strike-through jika selesai
- Waktu pelaksanaan dan pelaksana
- Thumbnail bukti (jika ada)
- Tombol "Tambah Aktivitas"

**Fitur:**
- Toggle status aktivitas dengan klik checkbox
- Lihat bukti yang sudah upload
- Tambah aktivitas baru
- Edit/hapus aktivitas (melalui icon aksi)

---

### Tab 2: STATUS & BUKTI
**Konten:**
- **Progress Card**: Persentase, progress bar, dan info selesai
- **Bukti Card**: Total file bukti dari semua aktivitas
- **Informasi Card**: Pelaksana, pengawas, kategori

**Fitur:**
- Progress visual dengan bar chart
- Ringkasan bukti terupload
- Informasi pekerjaan lengkap
- Color-coded cards (blue, blue, purple)

---

### Tab 3: AKSI
**Konten:**
- Tombol "Lihat Detail Lengkap" (biru) → ke halaman /pekerjaan/{id}/
- Tombol "Edit Pekerjaan" (amber) → buka modal edit
- Tombol "Hapus Pekerjaan" (merah) → delete dengan konfirmasi

**Fitur:**
- Navigasi ke detail page
- Edit informasi pekerjaan
- Delete pekerjaan (dengan confirm dialog)

---

## 🎯 Features

### Status Badge Dinamis
```javascript
if (completedActivities === totalActivities && totalActivities > 0) {
  statusBadge = 'SELESAI'; // Green
} else if (completedActivities === 0 && totalActivities > 0) {
  statusBadge = 'BELUM'; // Red
} else {
  statusBadge = 'PROSES'; // Yellow
}
```

### Progress Calculation
```javascript
progres = (completedActivities / totalActivities) * 100
```

### Bukti Counter
```javascript
buktiTotal = activities.reduce((sum, a) => 
  sum + (a.bukti_urls?.length || 0), 0
)
```

---

## 🎨 Styling Classes

### Card Container
- `work-card` - Main card wrapper
- `bg-white rounded-2xl shadow-sm border border-gray-100`

### Header
- `bg-gradient-to-r from-gray-50 to-white` - Gradient background
- Status badge dengan color classes: `bg-yellow-100 text-yellow-700`

### Tabs
- `work-tab` - Tab button
- `work-tab-content` - Tab content container
- Active state: `border-b-red-800 text-red-800`

### Progress Bar
- `h-2 bg-gray-200 rounded-full` - Container
- `bg-red-800` - Progress fill

---

## 🔄 User Flow

### 1. View Aktivitas
```
User clicks tab "AKTIVITAS" 
  → Show list aktivitas
  → Can toggle status
  → Can upload bukti
  → Can add new aktivitas
```

### 2. View Status & Bukti
```
User clicks tab "STATUS & BUKTI"
  → Show progress percentage
  → Show progress bar
  → Show bukti count
  → Show pekerjaan info
```

### 3. Perform Actions
```
User clicks tab "AKSI"
  → Can view full details
  → Can edit pekerjaan
  → Can delete pekerjaan
```

---

## ✅ Testing Checklist

- [x] Tab switching works correctly
- [x] Status badge shows correct color
- [x] Progress calculation accurate
- [x] Bukti counter correct
- [x] Delete function implemented
- [x] Icons load properly with lucide
- [x] Responsive on mobile (flex wrap)
- [x] Tab content toggles properly

---

## 🚀 Deployment Notes

1. Clear browser cache to see new layout
2. JavaScript changes in project_detail.js
3. No database schema changes needed
4. No new API endpoints needed
5. All changes backward compatible

---

## 📱 Responsive Design

### Mobile (< 640px)
- Tab text wraps properly
- Buttons stack if needed
- Icons remain visible

### Tablet (640px - 1024px)
- Tab layout preserved
- Full feature set available

### Desktop (> 1024px)
- Optimal tab width
- Full card width utilized
- All features fully visible

---

## 🔗 Related Files

- `backend/api/templates/project_detail.html` - No changes needed
- `backend/api/static/css/responsive.css` - No changes needed
- `backend/api/static/js/project_detail.js` - **MODIFIED**

---

## 📝 API Integration

No new API endpoints required. Uses existing:
- `GET /proyek/{id}/` - Fetch project data
- `PATCH /aktivitas/{id}/toggle_selesai/` - Toggle activity status
- `DELETE /pekerjaan/{id}/` - Delete work
- `POST /pekerjaan/` - Create work
- `PATCH /pekerjaan/{id}/` - Update work

---

## 🎓 Implementation Details

### renderWorks() Function
```javascript
// Maps work array to:
// 1. Header with status badge
// 2. Tab navigation
// 3. Three tab contents with different layouts
// 4. Dynamic styling based on completion status
// 5. All icons and timestamps
```

### switchWorkTab() Function
```javascript
// Query selectors for specific work ID
// Toggle class states:
//   - .hidden / .block for content
//   - .border-b-red-800 / .border-b-transparent for tabs
//   - .text-red-800 / .text-gray-600 for text
```

### deleteWork() Function
```javascript
// DELETE to /pekerjaan/{workId}/
// Show success toast
// Reload entire project data
```

---

## 🎉 Result

Layout yang lebih terorganisir, intuitif, dan sesuai dengan wireframe user!
