# Use Case Diagram — PROMANAGE (v2)

Format: Mermaid  
Render di: https://mermaid.live

---

## Definisi Aktor

| Aktor | Peran |
|-------|-------|
| **Project Manager (PM)** | Pengguna utama aplikasi PROMANAGE. Mengelola proyek, pekerjaan, aktivitas, laporan, dan menerima submission dari tim |
| **Engineer / Tim Pelaksana** | Aktor eksternal yang mengirim tugas (Task Submission) ke dalam sistem PROMANAGE |
| **Sistem (PROMANAGE)** | Aktor internal yang memproses data, menghasilkan notifikasi, menghitung progres, dan menghasilkan laporan otomatis |

---

## Use Case Diagram

```mermaid
%%{init: {
  'theme': 'base',
  'themeVariables': {
    'primaryColor': '#fef2f2',
    'primaryBorderColor': '#b91c1c',
    'primaryTextColor': '#0f172a',
    'lineColor': '#475569',
    'edgeLabelBackground': '#ffffff'
  }
}}%%

graph LR

%% ══════════════ AKTOR ══════════════
    PM(["🧑‍💼 Project Manager\n─────────────\nPengguna utama\naplikasi PROMANAGE"])
    ENG(["👷 Engineer /\nTim Pelaksana\n─────────────\nPengirim tugas\nke sistem"])
    SYS(["⚙️ Sistem\nPROMANAGE\n─────────────\nPemroses data\n& notifikasi"])

%% ══════════════ SISTEM BOUNDARY ══════════════
    subgraph APP ["🖥️  PROMANAGE — Batas Sistem"]

    %% ─── AUTENTIKASI ───
        subgraph UC_AUTH ["🔐 Autentikasi & Akun"]
            UC01(["UC01\nDaftar Akun Baru"])
            UC02(["UC02\nLogin"])
            UC03(["UC03\nLogout"])
            UC04(["UC04\nKelola Profil &\nFoto"])
        end

    %% ─── NAVIGASI ───
        subgraph UC_NAV ["🏠 Navigasi Halaman"]
            UC05(["UC05\nLihat Landing Page\n/ Home"])
            UC06(["UC06\nLihat Halaman\nAbout"])
        end

    %% ─── PROYEK ───
        subgraph UC_PROJ ["📁 Kelola Proyek"]
            UC07(["UC07\nLihat Daftar\nProyek"])
            UC08(["UC08\nBuat Proyek Baru"])
            UC09(["UC09\nEdit Proyek"])
            UC10(["UC10\nTutup Proyek"])
            UC11(["UC11\nLihat Detail\nProyek"])
            UC22(["UC22\nCari & Filter\nProyek"])
        end

    %% ─── PEKERJAAN ───
        subgraph UC_WORK ["🔧 Kelola Pekerjaan"]
            UC12(["UC12\nBuat Pekerjaan"])
            UC13(["UC13\nLihat Detail\nPekerjaan"])
        end

    %% ─── AKTIVITAS ───
        subgraph UC_ACT ["✅ Kelola Aktivitas"]
            UC14(["UC14\nBuat Aktivitas"])
            UC15(["UC15\nTandai Aktivitas\nSelesai"])
            UC16(["UC16\nUpload Bukti\nAktivitas"])
            UC17(["UC17\nLihat Bukti\nAktivitas"])
        end

    %% ─── LAPORAN ───
        subgraph UC_RPT ["📊 Laporan & Ekspor"]
            UC18(["UC18\nLihat Dashboard\n& Statistik"])
            UC19(["UC19\nLihat Laporan\nTugas"])
            UC23(["UC23\nMonitor Progress\nReal-time"])
            UC25(["UC25\nCetak PDF\nLaporan Tugas"])
            UC21a(["UC21a\nEkspor Proyek\n→ Excel"])
            UC21b(["UC21b\nEkspor Proyek\n→ PDF"])
            UC21c(["UC21c\nEkspor Semua\nProyek → Excel"])
            UC21d(["UC21d\nEkspor Semua\nProyek → PDF"])
        end

    %% ─── SUBMISSION ───
        subgraph UC_SUB ["📤 Pengiriman & Penerimaan Tugas"]
            UC20(["UC20\nKirim Task\nSubmission"])
            UC26(["UC26\nTerima & Update\nStatus Submission"])
            UC24(["UC24\nKirim Proyek\nke Engineer"])
        end

    end

%% ══════════════ RELASI PM → USE CASE ══════════════
    PM --- UC01
    PM --- UC02
    PM --- UC03
    PM --- UC04
    PM --- UC05
    PM --- UC06
    PM --- UC07
    PM --- UC08
    PM --- UC09
    PM --- UC10
    PM --- UC11
    PM --- UC12
    PM --- UC13
    PM --- UC14
    PM --- UC15
    PM --- UC16
    PM --- UC17
    PM --- UC18
    PM --- UC19
    PM --- UC21a
    PM --- UC21b
    PM --- UC21c
    PM --- UC21d
    PM --- UC22
    PM --- UC23
    PM --- UC24
    PM --- UC25
    PM --- UC26

%% ══════════════ RELASI ENGINEER → USE CASE ══════════════
    ENG --- UC20

%% ══════════════ RELASI SISTEM → USE CASE ══════════════
    SYS -. "generate JWT\n& validasi token" .-> UC02
    SYS -. "hitung progres\naktivitas" .-> UC23
    SYS -. "notifikasi ke PM\nsaat tugas masuk" .-> UC20
    SYS -. "notifikasi ke Tim\nsaat status berubah" .-> UC26
    SYS -. "generate PDF\n/ Excel" .-> UC21a
    SYS -. "generate PDF\n/ Excel" .-> UC21b
    SYS -. "generate PDF\n/ Excel" .-> UC21c
    SYS -. "generate PDF\n/ Excel" .-> UC21d
    SYS -. "generate PDF\nper kategori" .-> UC25
```

---

## Diagram Terpisah — Fokus Interaksi 3 Aktor

```mermaid
%%{init: {'theme': 'base'}}%%

graph TB

%% AKTOR
    PM(["🧑‍💼 Project Manager"])
    ENG(["👷 Engineer /\nTim Pelaksana"])
    SYS(["⚙️ Sistem"])

    subgraph BATAS_SISTEM ["PROMANAGE — Batas Sistem"]

        subgraph KELOLA ["PM Mengelola Proyek"]
            A1(["Buat / Edit Proyek"])
            A2(["Tambah Pekerjaan\n& Aktivitas"])
            A3(["Monitor Progress\n& Dashboard"])
            A4(["Ekspor Laporan\nPDF / Excel"])
            A5(["Lihat Laporan\nTugas 3 Kategori"])
        end

        subgraph KOMUNIKASI ["Alur Pengiriman Tugas"]
            B1(["Kirim Proyek\nke Engineer"])
            B2(["Engineer Kirim\nTask Submission"])
            B3(["PM Terima &\nReview Submission"])
            B4(["PM Update Status\nApproved / Rejected"])
        end

        subgraph NOTIF ["Notifikasi Otomatis"]
            N1(["Notifikasi masuk\nke PM"])
            N2(["Notifikasi status\nke Engineer"])
        end

    end

%% RELASI PM
    PM -->|"mengelola"| A1
    PM -->|"mengelola"| A2
    PM -->|"memantau"| A3
    PM -->|"mengekspor"| A4
    PM -->|"melihat"| A5
    PM -->|"mengirim"| B1
    PM -->|"mereview"| B3
    PM -->|"memperbarui"| B4

%% RELASI ENGINEER
    ENG -->|"mengirim\ntugas"| B2

%% ALUR KOMUNIKASI
    B1 -->|"diterima oleh"| ENG
    B2 -->|"masuk ke sistem"| B3
    B4 -->|"diterima oleh"| ENG

%% RELASI SISTEM
    SYS -->|"buat otomatis"| N1
    SYS -->|"buat otomatis"| N2
    B2 -.->|"trigger"| N1
    B4 -.->|"trigger"| N2
    N1 -.->|"diterima"| PM
    N2 -.->|"diterima"| ENG
```

---

## Tabel Relasi Aktor & Use Case

### Project Manager (PM)
> Pengguna utama yang memakai semua fitur PROMANAGE

| Kelompok | Use Case |
|----------|----------|
| Autentikasi | UC01 Daftar, UC02 Login, UC03 Logout, UC04 Kelola Profil |
| Navigasi | UC05 Home, UC06 About |
| Proyek | UC07 Lihat Daftar, UC08 Buat, UC09 Edit, UC10 Tutup, UC11 Detail |
| Pekerjaan | UC12 Buat, UC13 Detail |
| Aktivitas | UC14 Buat, UC15 Toggle Selesai, UC16 Upload Bukti, UC17 Lihat Bukti |
| Laporan | UC18 Dashboard, UC19 Laporan Tugas, UC23 Progress, UC25 Cetak PDF |
| Ekspor | UC21a Excel, UC21b PDF, UC21c Excel Semua, UC21d PDF Semua |
| Pencarian | UC22 Cari & Filter |
| Komunikasi | UC24 Kirim ke Engineer, UC26 Terima & Update Status Submission |

**Total: 25 Use Case**

---

### Engineer / Tim Pelaksana
> Aktor eksternal yang mengirim tugas/pekerjaan ke sistem

| Kelompok | Use Case |
|----------|----------|
| Pengiriman Tugas | UC20 Kirim Task Submission (file, deadline, kategori) |

**Total: 1 Use Case**

> Engineer menerima penugasan dari PM (UC24), mengerjakan, lalu mengirim hasilnya ke sistem (UC20). Sistem otomatis memberi notifikasi ke PM.

---

### Sistem / PROMANAGE (Aktor Internal)
> Memproses secara otomatis tanpa interaksi langsung user

| Fungsi | Dipicu Oleh |
|--------|------------|
| Generate & validasi JWT token | UC02 Login |
| Hitung progres % aktivitas | UC15 Toggle Selesai |
| Notifikasi ke PM saat submission masuk | UC20 Submit Task |
| Notifikasi ke Engineer saat status berubah | UC26 Update Status |
| Generate file PDF laporan | UC21b, UC21d, UC25 |
| Generate file Excel laporan | UC21a, UC21c |

---

## Alur Utama Interaksi 3 Aktor

```
PM                    SISTEM               ENGINEER
│                        │                     │
│── Buat Proyek ────────>│                     │
│── Tambah Pekerjaan ───>│                     │
│── Kirim ke Engineer ──>│──── Notifikasi ─────>│
│                        │                     │
│                        │<── Submit Tugas ─────│
│<── Notifikasi ─────────│                     │
│                        │                     │
│── Review Submission ──>│                     │
│── Update Status ───────>│──── Notifikasi ─────>│
│   (Approved/Rejected)  │                     │
│                        │                     │
│── Export Laporan ─────>│                     │
│<── PDF / Excel ────────│                     │
```
