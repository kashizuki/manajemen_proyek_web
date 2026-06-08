# Use Case Diagram — PROMANAGE (v3)

Format: Mermaid Flowchart  
Render di: https://mermaid.live

```mermaid
flowchart TB

%% =============================================
%% AKTOR
%% =============================================
subgraph Aktor
    PM["🎯 Project Manager<br/>Pembuat & Pengelola Proyek"]
    ENG["👷 Engineer / Tim Pelaksana<br/>Pengirim Tugas ke Sistem"]
    SYS["⚙️ Sistem PROMANAGE<br/>Penerima & Pemroses Tugas"]
end

%% =============================================
%% TITIK MASUK
%% =============================================
Landing["🏠 Landing Page<br/>Hero, Fitur Utama, About, CTA"]
    -->|"Klik Login / Daftar"| AuthModal["🔐 Auth Modal<br/>Login & Register"]

AuthModal -->|"Login Sukses"| Dashboard

%% =============================================
%% DASHBOARD
%% =============================================
Dashboard["📊 Dashboard / Home<br/>Ringkasan Proyek & Statistik<br/>Chart: Status, Pekerjaan, Progress"]
    -->|"Navigasi"| ProjectsList["📁 Daftar Proyek"]

Dashboard -->|"Profile"| Profile["👤 Profile Screen<br/>Lihat & Update Profil<br/>Upload Foto"]

Dashboard -->|"Laporan Tugas"| TaskReport["📋 Laporan Tugas<br/>3 Kategori:<br/>Implementation · Creation · Engineering"]

%% =============================================
%% DAFTAR PROYEK
%% =============================================
ProjectsList -->|"Tampilkan"| CardGrid["🗂️ Card Grid View<br/>Kartu per Proyek<br/>(nama, lokasi, progress bar)"]

ProjectsList -->|"Gunakan"| Search["🔍 Search Bar<br/>Cari berdasarkan<br/>nama / lokasi"]

ProjectsList -->|"Gunakan"| Filter["🔽 Filter & Sort<br/>Filter: Aktif / Selesai / Tertunda<br/>Sort: tanggal, nama"]

ProjectsList -->|"Export Semua"| ExportAll["💾 Export Global<br/>Semua Proyek → Excel / PDF"]

CardGrid -->|"Klik Card"| ProjectDetail

%% =============================================
%% PROJECT CREATION (PM only)
%% =============================================
PM -->|"Buat Proyek"| CreateProject["🧙 Project Creation Wizard<br/>Step 1: Data Proyek<br/>Step 2: Tambah Pekerjaan<br/>Step 3: Tambah Aktivitas"]

CreateProject -->|"Selesai"| ProjectsList

%% =============================================
%% PROJECT DETAIL FLOW
%% =============================================
ProjectDetail["🔍 Project Detail<br/>Header Info, Progress Bar<br/>Gantt Chart Timeline<br/>Daftar Pekerjaan"]
    -->|"Lihat Pekerjaan"| WorkDetail["🔧 Work / Pekerjaan Detail<br/>Nama, Kategori, Tanggal<br/>Progress Aktivitas<br/>Tab: Aktivitas · Status · Aksi"]

ProjectDetail -->|"Tutup Proyek"| CloseProject["🔒 Tutup Proyek<br/>Set status = Selesai<br/>sudah_selesai = True"]

ProjectDetail -->|"Kirim ke Engineer"| SendEng["📨 Kirim ke Engineer<br/>Buat notifikasi<br/>engineer_submission"]

ProjectDetail -->|"Export Proyek"| ExportProj["💾 Export Proyek<br/>Excel / PDF"]

WorkDetail -->|"Lihat Aktivitas"| ActivityDetail["✅ Aktivitas Detail<br/>Nama, Waktu, Pelaksana<br/>Status: Selesai / Belum"]

%% --- TOGGLE STATUS ---
ActivityDetail -->|"Centang Selesai"| ToggleStatus["☑️ Toggle Status<br/>Selesai ↔ Belum<br/>Update progress otomatis"]

ToggleStatus -->|"Kembali"| ActivityDetail

%% --- UPLOAD BUKTI ---
ActivityDetail -->|"Upload Bukti"| EvidenceUpload["📎 Evidence Upload<br/>Foto / Video / Dokumen<br/>untuk Aktivitas"]

EvidenceUpload -->|"Submit Bukti"| ActivityDetail

%% --- EVALUASI ---
ActivityDetail -->|"Tambah Evaluasi"| Evaluation["📝 Evaluasi & Rencana<br/>Catatan evaluasi<br/>Rencana tambahan"]

Evaluation -->|"Simpan"| ActivityDetail

%% =============================================
%% LAPORAN TUGAS & CETAK PDF
%% =============================================
TaskReport -->|"Cetak PDF"| PrintAll["🖨️ Cetak PDF Semua Proyek<br/>Header merah per proyek<br/>3 kolom kategori<br/>List pekerjaan & aktivitas"]

TaskReport -->|"Cetak PDF Proyek Ini"| PrintOne["🖨️ Cetak PDF per Proyek<br/>Implementation · Creation · Engineering<br/>Status sinkronisasi per kategori"]

%% =============================================
%% PENGIRIMAN TUGAS (Engineer → Sistem)
%% =============================================
SendEng -->|"Diterima oleh"| ENG

ENG -->|"Kirim Task Submission"| TaskSubmissionForm["📤 Task Submission Form<br/>Kategori: Impl / Creation / Eng<br/>Judul, Deskripsi, File, Deadline"]

TaskSubmissionForm -->|"Kirim Tugas"| TaskSubmissionList["📋 Task Submission List<br/>Daftar semua submission<br/>Filter by kategori / status"]

TaskSubmissionForm -->|"Simpan Draft"| TaskSubmissionList

%% =============================================
%% PENERIMAAN TUGAS (Sistem / PM mereview)
%% =============================================
TaskSubmissionList -->|"Review Submission"| ReviewTask["🔎 Review Task<br/>Lihat detail submission<br/>File, deskripsi, deadline"]

ReviewTask -->|"Update Status"| UpdateStatus["🏷️ Update Status<br/>approved / rejected / reviewed"]

UpdateStatus -->|"Notifikasi otomatis ke Engineer"| SYS
SYS -->|"Notifikasi diterima"| ENG

%% =============================================
%% NAVIGASI BALIK
%% =============================================
CloseProject -->|"Kembali"| ProjectDetail
ProjectDetail -->|"Kembali"| ProjectsList
WorkDetail -->|"Kembali"| ProjectDetail
ActivityDetail -->|"Kembali"| WorkDetail
TaskReport -->|"Kembali"| Dashboard

%% =============================================
%% RELASI AKTOR
%% =============================================
PM -->|"include"| Landing
PM -->|"include"| Dashboard
PM -->|"include"| ProjectsList
PM -->|"include"| ProjectDetail
PM -->|"include"| WorkDetail
PM -->|"include"| ActivityDetail
PM -->|"include"| TaskReport
PM -->|"include"| TaskSubmissionList
PM -->|"include"| ReviewTask
PM -->|"include"| UpdateStatus
PM -->|"include"| Profile

ENG -->|"include"| TaskSubmissionForm
ENG -->|"include"| TaskSubmissionList

SYS -->|"proses"| UpdateStatus
SYS -->|"generate"| PrintAll
SYS -->|"generate"| PrintOne
SYS -->|"generate"| ExportAll
SYS -->|"generate"| ExportProj
SYS -->|"hitung progres"| ToggleStatus
```

---

## Keterangan Aktor

| Aktor | Deskripsi | Use Case Utama |
|-------|-----------|----------------|
| 🎯 **Project Manager** | Pengguna utama aplikasi. Membuat & mengelola semua proyek, pekerjaan, aktivitas, laporan. Mereview dan memperbarui status submission dari Engineer | Semua fitur kecuali kirim submission |
| 👷 **Engineer / Tim Pelaksana** | Aktor eksternal. Menerima penugasan proyek dari PM, lalu mengirim hasil kerja (Task Submission) ke sistem | Kirim Task Submission, Lihat daftar submission |
| ⚙️ **Sistem PROMANAGE** | Aktor internal. Memproses data otomatis: generate JWT, hitung progres, kirim notifikasi ke PM & Engineer, generate laporan PDF/Excel | Notifikasi otomatis, hitung progres, generate file |

---

## Alur Komunikasi 3 Aktor

```
PM                        SISTEM                    ENGINEER
│                            │                           │
│── Login ──────────────────>│                           │
│── Buat Proyek ────────────>│                           │
│── Tambah Pekerjaan ───────>│                           │
│── Kirim ke Engineer ───────>── Notifikasi ────────────>│
│                            │                           │
│                            │<── Kirim Task Submission ─│
│<── Notifikasi ke PM ───────│                           │
│                            │                           │
│── Review Submission ──────>│                           │
│── Update Status ───────────>── Notifikasi ────────────>│
│   (Approved / Rejected)    │                           │
│                            │                           │
│── Export / Cetak PDF ─────>│                           │
│<── File PDF / Excel ───────│                           │
```
