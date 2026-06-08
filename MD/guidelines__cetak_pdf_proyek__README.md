# Cetak PDF Proyek Ini — Semua Kode Lengkap

## Daftar File

| File | Platform | Isi |
|------|----------|-----|
| `django_views_export.py` | Django | View + builder PDF (fungsi utama) |
| `django_urls.py`         | Django | URL routing endpoint |
| `django_models_relevant.py` | Django | Field model yang dibaca PDF |
| `web_task_report_js.js`  | Web    | JS `downloadProjectTaskPdf()` + tombol HTML |
| `api_service.dart`       | Flutter | HTTP service download PDF |
| `cetak_pdf_button.dart`  | Flutter | Widget tombol dengan loading state |
| `task_report_screen.dart`| Flutter | Screen lengkap laporan tugas |

---

## Alur Kerja

```
Pengguna klik "Cetak PDF Proyek Ini"
          │
          │  Web: downloadProjectTaskPdf(projectId, projectName)
          │  Flutter: TaskReportPdfService.downloadProjectPdf(...)
          │
          ▼
GET /api/reports/task-report/{project_id}/pdf/
Authorization: Bearer <token>
          │
          ▼  (Django — urls.py)
export_task_report_project_pdf(request, project_id)
          │
          ▼  (Django — views_export.py)
Proyek.objects.prefetch_related('pekerjaan__aktivitas').get(id=project_id)
          │
          ▼
_build_task_report_elements([project], styles, user_name)
  ├── Header bar merah  (nama + badge AKTIF/SELESAI/TERTUNDA)
  ├── Meta chips        (lokasi, tanggal, pelaksana, pembimbing)
  ├── 3 Stat Cards      (Pekerjaan / Aktivitas selesai/total / Progres %)
  ├── Header "Tempat Pengumpulan Tugas"
  └── 3 Kolom Kategori
        ├── Implementation (biru)
        │     ├── Ikon I + badge TERHUBUNG API
        │     ├── Deskripsi
        │     ├── Status box: "X pekerjaan ✓ Data tersedia" atau "Menunggu..."
        │     └── List: NamaPekerjaan (done/total)
        │              ✓ NamaAktivitas — Pelaksana
        │              ○ NamaAktivitas — Pelaksana
        ├── Creation (oranye)   — struktur sama
        └── Engineering (hijau) — struktur sama
          │
          ▼
SimpleDocTemplate.build() → draw_header_footer() per halaman
          │
          ▼
HttpResponse(content_type='application/pdf')
filename: LaporanTugas_NamaProyek_2026-06-07.pdf
          │
          ▼
Browser/Flutter menerima file → trigger download → buka PDF
```

---

## Django — Cara Pasang

### 1. `views_export.py` — tambahkan 3 bagian ini

```python
# Bagian 1: Konstanta kategori
KATEGORI_META = {
    'implementation': { 'label': 'Implementation', 'color': ..., 'bg': ... },
    'creation':       { 'label': 'Creation',       'color': ..., 'bg': ... },
    'engineering':    { 'label': 'Engineering',    'color': ..., 'bg': ... },
}

# Bagian 2: Builder elemen PDF
def _build_task_report_elements(projects, styles, user_name):
    # ... (lihat django_views_export.py)

# Bagian 3: Dua view endpoint
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_task_report_project_pdf(request, project_id):
    # Download PDF satu proyek

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_task_report_pdf(request):
    # Download PDF semua proyek
```

### 2. `urls.py` — tambahkan 2 path

```python
from .views_export import export_task_report_pdf, export_task_report_project_pdf

urlpatterns = [
    # ... path lama tetap ada ...

    # TAMBAHAN:
    path('api/reports/task-report/pdf/',
         export_task_report_pdf,
         name='export_task_report_pdf'),

    path('api/reports/task-report/<str:project_id>/pdf/',
         export_task_report_project_pdf,
         name='export_task_report_project_pdf'),
]
```

### 3. Model yang dibutuhkan

| Model | Field kritis |
|-------|-------------|
| `Proyek` | `id`, `nama`, `lokasi`, `tanggal_mulai`, `tanggal_selesai`, `pelaksana`, `pengawas`, `status`, `sudah_selesai` |
| `Pekerjaan` | `nama`, `kategori` (nilai: `implementation`/`creation`/`engineering`) |
| `Aktivitas` | `nama`, `pelaksana`, `selesai` |

---

## Web — Cara Pasang

### Di `task_report.html`, dalam fungsi `projectCardHtml(p)`:

```html
<!-- Setelah </div> penutup pcoll-grid -->
<div style="padding:12px 16px; border-top:1px solid #f1f5f9;
            display:flex; align-items:center; justify-content:space-between;
            gap:10px; flex-wrap:wrap;">
  <p style="font-size:11px; color:#94a3b8; margin:0;">
    Unduh laporan kategori proyek ini dalam format PDF
  </p>
  <button onclick="downloadProjectTaskPdf('${esc(String(p.id))}', '${esc(p.nama).replace(/'/g, "\\'")}')">
    Cetak PDF Proyek Ini
  </button>
</div>
```

### Fungsi JS (di block `extra_js`):

```javascript
async function downloadProjectTaskPdf(projectId, projectName) {
  showToast(`Mengunduh PDF "${projectName}"...`, 'info');
  const r = await fetch(`/api/reports/task-report/${projectId}/pdf/`, {
    headers: { 'Authorization': `Bearer ${getToken()}` }
  });
  if (!r.ok) throw new Error('Gagal');
  const blob = await r.blob();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `laporan-tugas-${projectName}-${tanggal}.pdf`;
  a.click();
  showToast('PDF berhasil diunduh!', 'success');
}
```

---

## Flutter — Cara Pasang

### `pubspec.yaml`
```yaml
dependencies:
  http: ^1.2.0
  path_provider: ^2.1.2
  open_filex: ^1.4.1
  shared_preferences: ^2.2.2
  intl: ^0.19.0
```

### Pasang tombol di screen
```dart
import 'cetak_pdf_button.dart';

// Dalam widget tree project card:
CetakPdfProyekButton(
  projectId:   project.id,
  projectName: project.nama,
  token:       accessToken,   // dari SharedPreferences
)
```

### Atau panggil service langsung
```dart
import 'api_service.dart';

final file = await TaskReportPdfService.downloadProjectPdf(
  projectId:   'abc123',
  projectName: 'Nama Proyek',
  token:       accessToken,
);
if (file != null) {
  await TaskReportPdfService.openPdf(file); // buka langsung
}
```
