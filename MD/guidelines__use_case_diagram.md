# Use Case Diagram — PROMANAGE

Format: Mermaid  
Cara render: https://mermaid.live atau VS Code ekstensi Mermaid Preview

---

## Diagram Utama

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#fef2f2', 'primaryBorderColor': '#b91c1c', 'primaryTextColor': '#0f172a', 'lineColor': '#64748b', 'secondaryColor': '#f1f5f9'}}}%%

graph TD
    %% ─── AKTOR ───
    U(["👤 User\n(Mahasiswa)"])
    PM(["👨‍💼 Project Manager\n(Staff)"])
    SYS(["⚙️ System\n(Django + JWT)"])

    %% ─── SISTEM BOUNDARY ───
    subgraph PROMANAGE ["🖥️  PROMANAGE — Sistem Manajemen Proyek"]

        subgraph AUTH ["🔐 Autentikasi"]
            UC1["UC01\nRegister /\nBuat Akun Baru"]
            UC2["UC02\nLogin dengan JWT"]
            UC3["UC03\nLogout"]
        end

        subgraph PROFIL ["👤 Profil"]
            UC4["UC04\nLihat & Update Profil\n+ Upload Foto"]
        end

        subgraph HALAMAN ["📄 Halaman Publik"]
            UC5["UC05\nLihat Home /\nLanding Page"]
            UC6["UC06\nLihat About /\nTentang Kami"]
        end

        subgraph PROYEK ["📁 Manajemen Proyek"]
            UC7["UC07\nLihat Daftar\nSemua Proyek"]
            UC8["UC08\nBuat Proyek Baru\n(Wizard 3 Step)"]
            UC9["UC09\nEdit Proyek"]
            UC10["UC10\nTutup / Selesaikan\nProyek"]
            UC11["UC11\nLihat Detail Proyek\n+ Gantt Chart"]
            UC24["UC24\nKirim Proyek\nke Engineer"]
        end

        subgraph PEKERJAAN ["🔧 Manajemen Pekerjaan"]
            UC12["UC12\nBuat Pekerjaan /\nWork"]
            UC13["UC13\nLihat Detail\nPekerjaan"]
        end

        subgraph AKTIVITAS ["✅ Manajemen Aktivitas"]
            UC14["UC14\nBuat Aktivitas /\nTask"]
            UC15["UC15\nToggle Status\nSelesai Aktivitas"]
            UC16["UC16\nUpload Bukti\nAktivitas"]
            UC17["UC17\nLihat Bukti\nyang Diupload"]
        end

        subgraph LAPORAN ["📊 Laporan & Statistik"]
            UC18["UC18\nLihat Dashboard Stats\n/ Ringkasan"]
            UC19["UC19\nLihat Laporan Tugas\n(3 Kategori)"]
            UC23["UC23\nLihat Progress &\nStatistik Real-time"]
            UC25["UC25\nCetak PDF\nLaporan Tugas\nper Proyek"]
        end

        subgraph SUBMISSION ["📤 Task Submission"]
            UC20["UC20\nSubmit Task /\nTask Submission"]
            UC26["UC26\nUpdate Status\nTask Submission"]
        end

        subgraph EXPORT ["💾 Export Data"]
            UC21a["UC21a\nExport Proyek\nke Excel"]
            UC21b["UC21b\nExport Proyek\nke PDF"]
            UC21c["UC21c\nExport Semua\nProyek ke Excel"]
            UC21d["UC21d\nExport Semua\nProyek ke PDF"]
        end

        subgraph PENCARIAN ["🔍 Pencarian"]
            UC22["UC22\nCari & Filter\nProyek"]
        end

    end

    %% ─── RELASI USER ───
    U --> UC1
    U --> UC2
    U --> UC3
    U --> UC4
    U --> UC5
    U --> UC6
    U --> UC7
    U --> UC8
    U --> UC9
    U --> UC10
    U --> UC11
    U --> UC12
    U --> UC13
    U --> UC14
    U --> UC15
    U --> UC16
    U --> UC17
    U --> UC18
    U --> UC19
    U --> UC20
    U --> UC21a
    U --> UC21b
    U --> UC21c
    U --> UC21d
    U --> UC22
    U --> UC23
    U --> UC24
    U --> UC25

    %% ─── RELASI PM ───
    PM --> UC26
    PM --> UC18
    PM --> UC19

    %% ─── RELASI SYSTEM ───
    SYS -.->|"generate JWT"| UC2
    SYS -.->|"hitung progres"| UC23
    SYS -.->|"kirim notifikasi"| UC20
    SYS -.->|"kirim notifikasi"| UC26
```

---

## Diagram per Kelompok (Detail)

### 🔐 Autentikasi

```mermaid
%%{init: {'theme': 'base'}}%%
graph LR
    U(["👤 User"])
    SYS(["⚙️ System"])

    subgraph AUTH ["Autentikasi"]
        UC1["UC01 Register\n——————\nInput: nama, nim,\nemail, password\nOutput: JWT token\n+ data user"]
        UC2["UC02 Login\n——————\nInput: email, password\nOutput: JWT token\n+ data user"]
        UC3["UC03 Logout\n——————\nHapus token dari\nlocalStorage\nRedirect ke Home"]
    end

    U --> UC1
    U --> UC2
    U --> UC3
    SYS -.->|"validate & hash\npassword"| UC1
    SYS -.->|"generate &\nverify JWT"| UC2
    SYS -.->|"stateless:\nno server session"| UC3

    UC2 -.->|"<<include>>"| SYS
```

---

### 📁 Manajemen Proyek

```mermaid
%%{init: {'theme': 'base'}}%%
graph LR
    U(["👤 User"])

    subgraph PROYEK ["Manajemen Proyek"]
        UC7["UC07 Lihat Daftar Proyek\n——————\nFilter: status\nSearch: nama, lokasi"]
        UC8["UC08 Buat Proyek Baru\n——————\nStep 1: Data Proyek\nStep 2: Pekerjaan\nStep 3: Aktivitas"]
        UC9["UC09 Edit Proyek\n——————\nUbah: nama, deskripsi,\nlokasi, tanggal, dll"]
        UC10["UC10 Tutup Proyek\n——————\nSet: sudah_selesai=True\nstatus='Selesai'"]
        UC11["UC11 Lihat Detail\n——————\nGantt chart timeline\nDaftar pekerjaan\nProgress keseluruhan"]
        UC24["UC24 Kirim ke Engineer\n——————\nBuat notifikasi\nengineer_submission"]
    end

    U --> UC7
    U --> UC8
    U --> UC9
    U --> UC10
    U --> UC11
    U --> UC24

    UC8 -.->|"<<include>>"| UC12
    UC11 -.->|"<<include>>"| UC23
    UC9 -.->|"<<extend>>"| UC10

    UC12["UC12 Buat Pekerjaan"]
    UC23["UC23 Lihat Progress"]
```

---

### ✅ Manajemen Aktivitas & Bukti

```mermaid
%%{init: {'theme': 'base'}}%%
graph LR
    U(["👤 User"])
    SYS(["⚙️ System"])

    subgraph AKTIVITAS ["Aktivitas & Bukti"]
        UC14["UC14 Buat Aktivitas\n——————\nInput: nama, waktu,\npelaksana, id_pekerjaan"]
        UC15["UC15 Toggle Status\n——————\nToggle selesai\nTrue ↔ False\nUpdate progress %"]
        UC16["UC16 Upload Bukti\n——————\nMultipart file upload\n(foto/video/dokumen)"]
        UC17["UC17 Lihat Bukti\n——————\nTampilkan thumbnail\nBuka file di browser"]
    end

    U --> UC14
    U --> UC15
    U --> UC16
    U --> UC17

    SYS -.->|"hitung ulang\nprogres"| UC15
    UC16 -.->|"<<include>>"| UC17
```

---

### 📊 Laporan & Export

```mermaid
%%{init: {'theme': 'base'}}%%
graph LR
    U(["👤 User"])
    PM(["👨‍💼 Project Manager"])

    subgraph LAPORAN ["Laporan, Statistik & Export"]
        UC18["UC18 Dashboard Stats\n——————\n3 Chart.js:\n- Doughnut status\n- Bar pekerjaan\n- Doughnut progress\nTabel per proyek"]
        UC19["UC19 Laporan Tugas\n——————\n3 kategori:\nImplementation\nCreation\nEngineering"]
        UC23["UC23 Progress Real-time\n——————\nProgres % dihitung\ndari aktivitas selesai"]
        UC25["UC25 Cetak PDF\nper Proyek\n——————\nHeader merah\n3 kolom kategori\nList aktivitas"]
        UC21a["UC21a Export\nProyek → Excel"]
        UC21b["UC21b Export\nProyek → PDF"]
        UC21c["UC21c Export\nSemua → Excel"]
        UC21d["UC21d Export\nSemua → PDF"]
    end

    U --> UC18
    U --> UC19
    U --> UC23
    U --> UC25
    U --> UC21a
    U --> UC21b
    U --> UC21c
    U --> UC21d
    PM --> UC18
    PM --> UC19

    UC19 -.->|"<<include>>"| UC25
```

---

### 📤 Task Submission

```mermaid
%%{init: {'theme': 'base'}}%%
graph LR
    U(["👤 User"])
    PM(["👨‍💼 Project Manager"])
    SYS(["⚙️ System"])

    subgraph SUB ["Task Submission"]
        UC20["UC20 Submit Task\n——————\nInput: kategori, judul,\ndeskripsi, file, deadline\nStatus awal: submitted"]
        UC26["UC26 Update Status\n——————\nStatus:\napproved / rejected\n/ reviewed"]
    end

    U --> UC20
    PM --> UC26
    SYS -.->|"kirim notifikasi\nje PM (kategori=impl)"| UC20
    SYS -.->|"kirim notifikasi\nke submitter"| UC26
    UC20 -.->|"<<extend>>"| UC26
```

---

## Ringkasan Aktor & Hak Akses

| Aktor | Jumlah UC | Use Case |
|-------|-----------|----------|
| **User (Mahasiswa)** | 25 UC | UC01–UC25 (semua kecuali UC26) |
| **Project Manager (Staff)** | 3 UC | UC18 Dashboard, UC19 Laporan, UC26 Update Status |
| **System (Django+JWT)** | 5 UC (otomatis) | Generate JWT, Hitung progres, Kirim notifikasi, Validasi token |

---

## Daftar Lengkap Use Case

| Kode | Nama | Aktor | Endpoint |
|------|------|-------|----------|
| UC01 | Register / Buat Akun Baru | User | POST /api/auth/register/ |
| UC02 | Login dengan JWT | User | POST /api/auth/login/ |
| UC03 | Logout | User | POST /api/auth/logout/ |
| UC04 | Lihat & Update Profil + Foto | User | GET/PATCH /api/users/me/ |
| UC05 | Lihat Home / Landing Page | User | GET / |
| UC06 | Lihat About / Tentang Kami | User | GET /about/ |
| UC07 | Lihat Daftar Semua Proyek | User | GET /api/proyek/ |
| UC08 | Buat Proyek Baru (Wizard) | User | POST /api/proyek/ + /pekerjaan/ + /aktivitas/ |
| UC09 | Edit Proyek | User | PATCH /api/proyek/{id}/ |
| UC10 | Tutup / Selesaikan Proyek | User | PATCH /api/proyek/{id}/tutup/ |
| UC11 | Lihat Detail Proyek + Gantt | User | GET /api/proyek/{id}/ + /timeline/ |
| UC12 | Buat Pekerjaan / Work | User | POST /api/pekerjaan/ |
| UC13 | Lihat Detail Pekerjaan | User | GET /api/pekerjaan/{id}/ |
| UC14 | Buat Aktivitas / Task | User | POST /api/aktivitas/ |
| UC15 | Toggle Status Selesai | User | PATCH /api/aktivitas/{id}/toggle_selesai/ |
| UC16 | Upload Bukti Aktivitas | User | POST /api/bukti-aktivitas/ |
| UC17 | Lihat Bukti yang Diupload | User | file_url dari GET /api/proyek/{id}/ |
| UC18 | Lihat Dashboard Stats | User, PM | GET /api/proyek/dashboard_stats/ |
| UC19 | Lihat Laporan Tugas 3 Kategori | User, PM | GET /laporan-tugas/ |
| UC20 | Submit Task / Task Submission | User | POST /api/task-submissions/ |
| UC21a | Export Proyek → Excel | User | GET /api/reports/project/{id}/excel/ |
| UC21b | Export Proyek → PDF | User | GET /api/reports/project/{id}/pdf/ |
| UC21c | Export Semua Proyek → Excel | User | GET /api/reports/all/excel/ |
| UC21d | Export Semua Proyek → PDF | User | GET /api/reports/all/pdf/ |
| UC22 | Cari & Filter Proyek | User | Client-side + GET /api/proyek/?search= |
| UC23 | Lihat Progress & Statistik | User | Otomatis dari ProyekSerializer |
| UC24 | Kirim Proyek ke Engineer | User | POST /api/proyek/{id}/send_to_engineer/ |
| UC25 | Cetak PDF Laporan per Proyek | User | GET /api/reports/task-report/{id}/pdf/ |
| UC26 | Update Status Task Submission | PM | PATCH /api/task-submissions/{id}/update_status/ |
