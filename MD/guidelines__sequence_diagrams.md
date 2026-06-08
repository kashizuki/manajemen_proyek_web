# Sequence Diagrams — PROMANAGE (26 Fitur)

Format: Mermaid  
Cara render: paste ke https://mermaid.live atau buka di VS Code dengan ekstensi Mermaid

---

## 1. Register / Buat Akun Baru

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant LoginModal
    participant API as Django API
    participant DB as Database
    participant JWT

    User->>Browser: Klik tombol Register
    Browser->>LoginModal: openRegisterModal()
    LoginModal-->>User: Tampilkan form (Nama, NIM, Email, Password)

    User->>LoginModal: Isi form & klik Register
    LoginModal->>LoginModal: handleRegister(e)
    LoginModal->>API: POST /api/auth/register/\n{nama, nim, email, password}

    API->>API: RegisterSerializer.validate()\ncek password == password_confirm
    API->>DB: User.objects.create_user()\nhash password bcrypt
    DB-->>API: User object

    API->>JWT: generate_jwt(user)
    JWT-->>API: JWT token string

    API-->>LoginModal: 201 Created\n{success, access, refresh, token, user}

    LoginModal->>Browser: persistAuthSession(data)\nlocalStorage[access_token, user]
    LoginModal->>Browser: finishAuthSuccess("Registrasi berhasil!")
    Browser-->>User: Toast sukses + redirect /proyek/
```

---

## 2. Login dengan JWT

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant LoginModal
    participant API as Django API
    participant DB as Database
    participant JWT

    User->>Browser: Klik tombol Login
    Browser->>LoginModal: openLoginModal()
    LoginModal-->>User: Tampilkan form (Email, Password)

    User->>LoginModal: Isi form & klik Login
    LoginModal->>LoginModal: handleLogin(e)
    LoginModal->>API: POST /api/auth/login/\n{email, password}

    API->>API: LoginSerializer.validate()\ncek tidak kosong
    API->>DB: User.objects.get(email=email)
    DB-->>API: User object / DoesNotExist

    alt Email tidak ditemukan
        API-->>LoginModal: 401 {error: "Email atau kata sandi tidak sesuai."}
        LoginModal-->>User: Toast error
    else Akun tidak aktif
        API-->>LoginModal: 403 {error: "Akun tidak aktif."}
        LoginModal-->>User: Toast error
    else Password salah
        API->>API: verify_user_password() → False
        API-->>LoginModal: 401 {error: "Email atau kata sandi tidak sesuai."}
        LoginModal-->>User: Toast error
    else Login berhasil
        API->>API: verify_user_password() → True
        API->>JWT: generate_jwt(user)
        JWT-->>API: JWT token
        API->>API: build_auth_response(user)
        API-->>LoginModal: 200 {success, access, refresh, token, user}
        LoginModal->>Browser: persistAuthSession()\nlocalStorage[access_token, user]
        LoginModal->>Browser: finishAuthSuccess("Login berhasil!")
        Browser-->>User: Toast sukses + redirect /proyek/
    end
```

---

## 3. Logout

```mermaid
sequenceDiagram
    actor User
    participant Header
    participant Browser
    participant API as Django API
    participant LocalStorage

    User->>Header: Klik dropdown avatar → Logout
    Header->>Header: logout()
    Header->>API: POST /api/auth/logout/\nAuthorization: Bearer <token>
    Note over API: JWT stateless — tidak ada\ninvalidasi di server
    API-->>Header: 200 {success: true, message: "Logout berhasil."}

    Header->>LocalStorage: removeItem("access_token")
    Header->>LocalStorage: removeItem("refresh_token")
    Header->>LocalStorage: removeItem("user")
    Header->>Browser: window.location.href = "/"
    Browser-->>User: Redirect ke Home\nHeader tampilkan tombol Login/Register
```

---

## 4. Lihat & Update Profil (termasuk upload foto)

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant ProfilePage as profile.html
    participant API as Django API
    participant DB as Database
    participant Storage as Media Storage

    User->>Browser: Buka /profil/
    Browser->>API: GET /api/users/me/\nAuthorization: Bearer <token>
    API->>DB: User.objects.get(id=user_id dari JWT)
    DB-->>API: User object
    API-->>Browser: {id, email, nim, nama, profile_picture_url}
    Browser-->>User: Tampilkan data profil & foto

    User->>ProfilePage: Ubah nama/NIM/foto → klik Simpan
    ProfilePage->>API: PATCH /api/users/update_profile/\nAuthorization: Bearer <token>\nmultipart: {nama, nim, profile_picture}
    API->>DB: user.save() update fields
    alt Ada foto baru
        API->>Storage: Simpan file ke media/profile_pictures/
        Storage-->>API: URL foto baru
    end
    DB-->>API: User object terbaru
    API-->>ProfilePage: 200 {id, email, nim, nama, profile_picture_url}
    ProfilePage-->>User: Toast "Profil berhasil diperbarui"\nTampilkan data & foto terbaru
```

---

## 5. Lihat Halaman Home / Landing

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Django
    participant Header

    User->>Browser: Buka URL /
    Browser->>Django: GET /
    Django-->>Browser: Render home.html
    Browser->>Header: DOMContentLoaded → updateHeaderUI()
    Header->>Browser: Cek localStorage[access_token]
    alt Sudah login
        Header-->>Browser: Tampilkan avatar + nama user
    else Belum login
        Header-->>Browser: Tampilkan tombol Login/Register
    end
    Browser-->>User: Tampilkan landing page
```

---

## 6. Lihat Halaman About / Tentang Kami

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Django

    User->>Browser: Klik menu About / buka /about/
    Browser->>Django: GET /about/
    Django->>Django: AboutView.get_context_data()\nsiapkan: team_members, missions,\nvision, methodology_steps, impact_stats
    Django-->>Browser: Render about.html dengan context
    Browser-->>User: Tampilkan halaman About\n(tim, visi, misi, statistik dampak)
```

---

## 7. Lihat Daftar Semua Proyek

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant ProjectsPage as projects.html
    participant API as Django API
    participant DB as Database

    User->>Browser: Buka /proyek/
    Browser->>ProjectsPage: Render halaman
    ProjectsPage->>ProjectsPage: DOMContentLoaded\nisAuthenticated() cek token
    alt Token expired / tidak ada
        ProjectsPage-->>Browser: redirect /?login=1
    else Token valid
        ProjectsPage->>API: GET /api/proyek/\nAuthorization: Bearer <token>
        API->>DB: Proyek.objects.prefetch_related\n(pekerjaan__aktivitas__bukti).all()
        DB-->>API: List proyek + pekerjaan + aktivitas
        API-->>ProjectsPage: Array proyek dengan progres %
        ProjectsPage->>ProjectsPage: renderProjects()\nhitung progres tiap proyek
        ProjectsPage-->>User: Grid kartu proyek\n(nama, lokasi, tanggal, progress bar)
    end
```

---

## 8. Buat Proyek Baru (Wizard 3 Step)

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Wizard as Wizard Modal
    participant API as Django API
    participant DB as Database

    User->>Browser: Klik "Buat Proyek"
    Browser->>Wizard: openCreateProjectModal()
    Wizard-->>User: Step 1 — Form Data Proyek

    User->>Wizard: Isi (nama, deskripsi, lokasi,\ntanggal, pelaksana, supervisor) → Next
    Wizard->>Wizard: Validasi semua field\nSimpan ke draftProject

    Wizard-->>User: Step 2 — Tambah Pekerjaan
    User->>Wizard: Isi pekerjaan + pilih kategori → Tambah
    Wizard->>Wizard: draftWorks.push({nama, kategori, ...})
    User->>Wizard: Klik Next

    Wizard-->>User: Step 3 — Tambah Aktivitas
    User->>Wizard: Pilih pekerjaan, isi aktivitas → Tambah
    Wizard->>Wizard: draftActivities[workId].push(...)
    User->>Wizard: Klik Selesai

    Wizard->>API: POST /api/proyek/\n{nama, deskripsi, lokasi, tanggal, pelaksana, pengawas}
    API->>DB: Proyek.save()
    DB-->>API: proyek.id

    loop Setiap pekerjaan di draftWorks
        Wizard->>API: POST /api/pekerjaan/\n{id_proyek, nama, kategori, ...}
        API->>DB: Pekerjaan.save()
        DB-->>API: pekerjaan.id

        loop Setiap aktivitas di pekerjaan ini
            Wizard->>API: POST /api/aktivitas/\n{id_pekerjaan, nama, waktu, pelaksana}
            API->>DB: Aktivitas.save()
            DB-->>API: aktivitas.id
        end
    end

    Wizard-->>User: Toast "Proyek berhasil dibuat!"\nTutup modal + reload daftar proyek
```

---

## 9. Edit Proyek

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant DetailPage as project_detail.html
    participant API as Django API
    participant DB as Database

    User->>DetailPage: Klik edit pada proyek
    DetailPage-->>User: Tampilkan form edit (nama, deskripsi, dll)

    User->>DetailPage: Ubah data → Simpan
    DetailPage->>API: PATCH /api/proyek/{id}/\nAuthorization: Bearer <token>\n{nama, deskripsi, lokasi, ...}
    API->>DB: proyek.save()
    DB-->>API: Proyek terbaru
    API-->>DetailPage: 200 Proyek object terbaru
    DetailPage-->>User: Toast sukses + UI diperbarui

    alt Hanya ubah nama
        User->>DetailPage: Klik ubah nama
        DetailPage->>API: PATCH /api/proyek/{id}/ubah_nama/\n{nama: "Nama Baru"}
        API->>DB: proyek.nama = nama; proyek.save()
        DB-->>API: Proyek terbaru
        API-->>DetailPage: 200 Proyek object
        DetailPage-->>User: Nama proyek diperbarui
    end
```

---

## 10. Tutup / Selesaikan Proyek

```mermaid
sequenceDiagram
    actor User
    participant DetailPage as project_detail.html
    participant API as Django API
    participant DB as Database

    User->>DetailPage: Klik tombol "Tutup Proyek"
    DetailPage->>API: PATCH /api/proyek/{id}/tutup/\nAuthorization: Bearer <token>
    API->>DB: proyek.sudah_selesai = True\nproyek.status = "Selesai"\nproyek.save()
    DB-->>API: Proyek terbaru
    API-->>DetailPage: 200 {sudah_selesai: true, status: "Selesai"}
    DetailPage->>DetailPage: Update tombol jadi "Buka Kembali"\nBadge status → SELESAI (biru)
    DetailPage-->>User: Toast sukses + UI diperbarui
```

---

## 11. Lihat Detail Proyek (+ Gantt/Timeline)

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant DetailPage as project_detail.html
    participant API as Django API
    participant DB as Database
    participant ChartJS as Chart.js

    User->>Browser: Klik Detail proyek / buka /proyek/{id}/
    Browser->>API: GET /api/proyek/{id}/\nAuthorization: Bearer <token>
    API->>DB: Proyek.objects.prefetch_related\n(pekerjaan__aktivitas__bukti).get(id)
    DB-->>API: Proyek + pekerjaan + aktivitas + bukti
    API-->>Browser: Proyek object lengkap + progres %

    Browser->>DetailPage: renderProjectHeader()\nrenderWorks()\nrenderGanttChart()

    DetailPage->>ChartJS: new Chart(ganttCanvas, ...)\nLoop pekerjaan dengan tanggal_mulai & tanggal_selesai
    ChartJS-->>DetailPage: Render Gantt bar chart horizontal

    DetailPage-->>User: Tampilkan:\n- Info proyek (lokasi, tanggal, pelaksana)\n- Progress bar keseluruhan\n- Daftar pekerjaan dengan aktivitas\n- Gantt chart timeline
```

---

## 12. Buat Pekerjaan/Work di dalam Proyek

```mermaid
sequenceDiagram
    actor User
    participant DetailPage as project_detail.html
    participant Modal as add-work-modal
    participant API as Django API
    participant DB as Database

    User->>DetailPage: Klik "Tambah Pekerjaan"
    DetailPage->>Modal: openAddWorkModal()
    Modal-->>User: Form (Nama, Kategori, Deskripsi,\nTempat, Tanggal, Pelaksana, Supervisor)

    User->>Modal: Isi form → Submit
    Modal->>API: POST /api/pekerjaan/\nAuthorization: Bearer <token>\n{id_proyek, nama, kategori, deskripsi,\nlokasi, tanggal_mulai, tanggal_selesai,\npelaksana, pengawas}
    API->>DB: Pekerjaan.save(proyek=proyek)
    DB-->>API: Pekerjaan object
    API-->>Modal: 201 Pekerjaan object
    Modal->>DetailPage: closeModal() + loadProjectData()
    DetailPage-->>User: Toast sukses + pekerjaan baru muncul di daftar
```

---

## 13. Lihat Detail Pekerjaan/Work

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant WorkPage as work_detail.html
    participant API as Django API
    participant DB as Database

    User->>Browser: Klik "Lihat Detail Lengkap" pada pekerjaan
    Browser->>Browser: Navigasi ke /pekerjaan/{id}/
    Browser->>API: GET /api/pekerjaan/{id}/\nAuthorization: Bearer <token>
    API->>DB: Pekerjaan.objects.prefetch_related\n(aktivitas__bukti).get(id)
    DB-->>API: Pekerjaan + aktivitas + bukti
    API-->>Browser: Pekerjaan object lengkap

    Browser->>WorkPage: Render work_detail.html
    WorkPage-->>User: Tampilkan:\n- Info pekerjaan (kategori, lokasi, tanggal)\n- Progress aktivitas\n- Daftar aktivitas dengan status & bukti
```

---

## 14. Buat Aktivitas/Task

```mermaid
sequenceDiagram
    actor User
    participant DetailPage as project_detail.html
    participant Modal as add-activity-modal
    participant API as Django API
    participant DB as Database

    User->>DetailPage: Klik "Tambah Aktivitas" pada pekerjaan
    DetailPage->>Modal: openAddActivityModal(workId)
    Modal->>Modal: Simpan workId ke hidden input
    Modal-->>User: Form (Nama Aktivitas, Waktu, Pelaksana)

    User->>Modal: Isi form → Submit
    Modal->>Modal: handleActivitySubmit(e)\nGabungkan tanggal pekerjaan + jam input\n→ fullDateTime = "2026-06-08T09:00:00"
    Modal->>API: POST /api/aktivitas/\nAuthorization: Bearer <token>\n{id_pekerjaan, nama, waktu_pelaksanaan,\npelaksana}
    API->>DB: Aktivitas.save(pekerjaan=pekerjaan)
    DB-->>API: Aktivitas object
    API-->>Modal: 201 Aktivitas object
    Modal->>DetailPage: closeModal() + loadProjectData()
    DetailPage-->>User: Toast sukses + aktivitas baru muncul di list
```

---

## 15. Toggle Status Selesai Aktivitas

```mermaid
sequenceDiagram
    actor User
    participant DetailPage as project_detail.html
    participant API as Django API
    participant DB as Database

    User->>DetailPage: Klik checkbox aktivitas
    DetailPage->>API: PATCH /api/aktivitas/{id}/toggle_selesai/\nAuthorization: Bearer <token>
    Note over API: Jika body kosong → toggle (True↔False)\nJika body {selesai: true/false} → set nilai

    API->>DB: aktivitas.selesai = not aktivitas.selesai\naktivitas.save()
    DB-->>API: Aktivitas terbaru
    API-->>DetailPage: 200 {success: true, data: aktivitas}
    DetailPage->>DetailPage: loadProjectData()\nhitung ulang progres proyek
    DetailPage-->>User: Checkbox berubah warna hijau/abu\nProgress bar diperbarui
```

---

## 16. Upload Bukti Aktivitas

```mermaid
sequenceDiagram
    actor User
    participant DetailPage as project_detail.html
    participant Modal as upload-file-modal
    participant API as Django API
    participant DB as Database
    participant Storage as Media Storage

    User->>DetailPage: Klik ikon upload pada aktivitas
    DetailPage->>Modal: openUploadModal(activityId)
    Modal-->>User: Tampilkan opsi:\n- Pilih file dari device\n- Kamera (JS browser)\n- Voice recording

    User->>Modal: Pilih file → klik Upload
    Modal->>API: POST /api/bukti-aktivitas/\nAuthorization: Bearer <token>\nmultipart/form-data:\n{aktivitas: activityId, file: <file>}
    API->>Storage: Simpan file ke\nbukti_aktivitas/YYYY/MM/DD/
    Storage-->>API: Path file tersimpan
    API->>DB: BuktiAktivitas.save()\n{aktivitas, file, ukuran_file}
    DB-->>API: BuktiAktivitas object
    API-->>Modal: 201 {id, file_url, ukuran_file, diunggah_pada}
    Modal->>DetailPage: closeModal() + loadProjectData()
    DetailPage-->>User: Thumbnail bukti muncul di baris aktivitas
```

---

## 17. Lihat Bukti yang Sudah Diupload

```mermaid
sequenceDiagram
    actor User
    participant DetailPage as project_detail.html
    participant API as Django API
    participant Storage as Media Storage

    Note over DetailPage: Bukti dimuat otomatis saat\nloadProjectData() dipanggil

    DetailPage->>API: GET /api/proyek/{id}/
    API-->>DetailPage: Proyek + pekerjaan + aktivitas\n+ bukti[{id, file_url, ukuran_file}]

    DetailPage->>DetailPage: renderWorks()\nLoop aktivitas → render bukti_urls
    DetailPage-->>User: Tampilkan thumbnail gambar\ndi setiap baris aktivitas

    User->>DetailPage: Klik thumbnail bukti
    DetailPage->>Storage: Buka URL bukti di tab baru\n(a href=file_url target=_blank)
    Storage-->>User: File/gambar terbuka di browser
```

---

## 18. Lihat Dashboard Stats / Ringkasan Proyek

```mermaid
sequenceDiagram
    actor User
    participant ProjectsPage as projects.html
    participant API as Django API
    participant DB as Database
    participant ChartJS as Chart.js

    User->>ProjectsPage: Klik ikon grafik (Analytics)
    ProjectsPage->>ProjectsPage: toggleAnalytics()\ntampilkan #dashboard-analytics
    ProjectsPage->>API: GET /api/proyek/dashboard_stats/\nAuthorization: Bearer <token>
    API->>DB: Hitung:\n- status distribution\n- works per project\n- aktivitas done/total\n- progres per proyek
    DB-->>API: Aggregated stats
    API-->>ProjectsPage: {summary, portfolio, activities, project_breakdown}

    ProjectsPage->>ChartJS: new Chart → Doughnut status proyek
    ProjectsPage->>ChartJS: new Chart → Bar pekerjaan per proyek
    ProjectsPage->>ChartJS: new Chart → Doughnut progres aktivitas
    ChartJS-->>ProjectsPage: 3 chart dirender

    ProjectsPage->>ProjectsPage: Render tabel project_breakdown\n(nama, status, progress bar)
    ProjectsPage-->>User: Dashboard dengan 3 chart +\ntabel detail per proyek
```

---

## 19. Lihat Laporan Tugas (3 Kategori)

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant TaskReport as task_report.html
    participant API as Django API
    participant DB as Database

    User->>Browser: Buka /laporan-tugas/
    Browser->>TaskReport: Render halaman
    TaskReport->>TaskReport: DOMContentLoaded\nisAuthenticated() → cek token
    TaskReport->>API: GET /api/proyek/\nAuthorization: Bearer <token>
    API-->>TaskReport: List semua proyek

    loop Setiap proyek
        TaskReport->>API: GET /api/proyek/{id}/
        API->>DB: Proyek + pekerjaan(kategori) + aktivitas
        DB-->>API: Detail proyek
        API-->>TaskReport: Proyek object lengkap
    end

    TaskReport->>TaskReport: projectCardHtml(p)\nHitung stats (pekerjaan, aktivitas, progres%)\nFilter pekerjaan by kategori:\n→ implementation (biru)\n→ creation (oranye)\n→ engineering (hijau)

    TaskReport-->>User: Kartu per proyek dengan:\n- 3 stat cards\n- 3 kolom kategori (accordion mobile)\n- Status "Data tersedia" / "Menunggu sinkronisasi"\n- Tombol "Cetak PDF Proyek Ini"
```

---

## 20. Submit Task / Task Submission

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant SubPage as submissions.html
    participant API as Django API
    participant DB as Database
    participant Notif as Notification System

    User->>Browser: Buka /submissions/
    Browser->>SubPage: Render halaman
    SubPage->>API: GET /api/task-submissions/\nAuthorization: Bearer <token>
    API-->>SubPage: List semua submission

    User->>SubPage: Klik "Tambah Submission"
    SubPage-->>User: Form (kategori, judul, deskripsi,\nfile, deadline, project_id)

    User->>SubPage: Isi form → Submit
    SubPage->>API: POST /api/task-submissions/\nAuthorization: Bearer <token>\nmultipart: {category, title, description,\nfile, deadline_date, project_id}
    API->>API: perform_create()\nauto-fill submitted_by dari request.user
    API->>DB: TaskSubmission.save()
    DB-->>API: TaskSubmission object

    alt Kategori = implementation
        API->>DB: Cari PM (is_staff=True)
        API->>Notif: Notification.objects.create()\n{tipe: task_submitted, judul, pesan}
        DB-->>API: Notifikasi tersimpan
    end

    API-->>SubPage: 201 TaskSubmission object
    SubPage-->>User: Toast sukses + list diperbarui
```

---

## 21. Export Data (4 Varian)

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant API as Django API
    participant DB as Database
    participant Generator as PDF/Excel Generator

    Note over User,Generator: 21a — Export Satu Proyek ke Excel
    User->>Browser: Klik ikon Excel pada kartu proyek
    Browser->>API: GET /api/reports/project/{id}/excel/\nAuthorization: Bearer <token>
    API->>DB: Proyek + pekerjaan + aktivitas
    API->>Generator: openpyxl — buat worksheet\n(info proyek, aktivitas selesai/proses)
    Generator-->>API: File .xlsx di memory
    API-->>Browser: Response application/vnd.openxmlformats...\nfilename="Report_{nama}.xlsx"
    Browser-->>User: File Excel terunduh

    Note over User,Generator: 21b — Export Satu Proyek ke PDF
    User->>Browser: Klik ikon PDF pada kartu proyek
    Browser->>API: GET /api/reports/project/{id}/pdf/\nAuthorization: Bearer <token>
    API->>DB: Proyek + pekerjaan + aktivitas
    API->>Generator: reportlab — buat PDF\n(header, info proyek, tabel aktivitas,\nlembar pengesahan)
    Generator-->>API: File .pdf di memory
    API-->>Browser: Response application/pdf\nfilename="Report_{nama}.pdf"
    Browser-->>User: File PDF terunduh

    Note over User,Generator: 21c — Export Semua Proyek ke Excel
    User->>Browser: Klik tombol export → Pilih Excel
    Browser->>API: GET /api/reports/all/excel/\nAuthorization: Bearer <token>
    API->>DB: Proyek.objects.all() + semua pekerjaan
    API->>Generator: openpyxl — ringkasan + rincian per proyek
    Generator-->>API: File .xlsx
    API-->>Browser: Response xlsx\nfilename="Global_Portfolio_Report.xlsx"
    Browser-->>User: File Excel terunduh

    Note over User,Generator: 21d — Export Semua Proyek ke PDF
    User->>Browser: Klik tombol export → Pilih PDF
    Browser->>API: GET /api/reports/all/pdf/\nAuthorization: Bearer <token>
    API->>DB: Proyek.objects.all()
    API->>Generator: reportlab — dashboard summary +\nringkasan status + rincian + lembar pengesahan
    Generator-->>API: File .pdf
    API-->>Browser: Response pdf\nfilename="Global_Portfolio_Report.pdf"
    Browser-->>User: File PDF terunduh
```

---

## 22. Cari & Filter Proyek

```mermaid
sequenceDiagram
    actor User
    participant ProjectsPage as projects.html
    participant API as Django API
    participant DB as Database

    Note over User,DB: Pencarian dilakukan di client (data sudah dimuat)

    User->>ProjectsPage: Ketik di kotak pencarian
    ProjectsPage->>ProjectsPage: handleSearch()\nsearchQuery = input.value.toLowerCase()
    ProjectsPage->>ProjectsPage: applyFilters()\nfilter allProjects by:\nnama.includes(searchQuery) ||\nlokasi.includes(searchQuery)
    ProjectsPage-->>User: Grid proyek diperbarui real-time

    User->>ProjectsPage: Pilih filter status (Aktif/Selesai/Tertunda)
    ProjectsPage->>ProjectsPage: handleFilter()\nstatusFilterValue = select.value
    ProjectsPage->>ProjectsPage: applyFilters()\nfilter by p.status === statusFilterValue
    ProjectsPage-->>User: Grid proyek diperbarui

    Note over User,DB: Pencarian via API juga tersedia
    User->>ProjectsPage: (opsional) Trigger API search
    ProjectsPage->>API: GET /api/proyek/?search=keyword\nAuthorization: Bearer <token>
    API->>DB: Proyek.objects.filter(\nnama__icontains=keyword |\ndeskripsi__icontains=keyword |\nlokasi__icontains=keyword)
    DB-->>API: Filtered proyek list
    API-->>ProjectsPage: Array proyek hasil filter
    ProjectsPage-->>User: Grid proyek diperbarui
```

---

## 23. Progress & Statistik Real-time

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant API as Django API
    participant DB as Database

    Note over Browser,DB: Progres dihitung otomatis di serializer

    Browser->>API: GET /api/proyek/ atau GET /api/proyek/{id}/
    API->>DB: Proyek + pekerjaan + aktivitas
    DB-->>API: Raw data
    API->>API: ProyekSerializer.get_progres()\ntotal_activities = sum(aktivitas per pekerjaan)\ndone = sum(aktivitas.selesai == True)\nprogres = round(done/total * 100, 2)
    API-->>Browser: {progres: 65, progress_persen: 65, ...}

    Browser->>Browser: renderProjects()\nProgress bar width = progres%\nTeks "65%"
    Browser-->>User: Progress bar & persentase\ndiperbarui setiap loadProjectData()

    Note over Browser,DB: Update setelah toggle aktivitas
    User->>Browser: Toggle aktivitas selesai
    Browser->>API: PATCH /api/aktivitas/{id}/toggle_selesai/
    API->>DB: aktivitas.selesai = True
    DB-->>API: OK
    Browser->>API: GET /api/proyek/{id}/ (reload)
    API->>API: Hitung ulang progres
    API-->>Browser: progres baru (misal 70%)
    Browser-->>User: Progress bar naik ke 70%
```

---

## 24. Kirim Proyek ke Engineer

```mermaid
sequenceDiagram
    actor User
    participant ProjectsPage as projects.html
    participant API as Django API
    participant DB as Database

    User->>ProjectsPage: Klik tombol "Engineer" (ikon send) pada kartu proyek
    ProjectsPage->>ProjectsPage: sendToEngineer(projectId, projectName)
    ProjectsPage->>ProjectsPage: showToast("Mengirimkan...", "info")
    ProjectsPage->>API: POST /api/proyek/{id}/send_to_engineer/\nAuthorization: Bearer <token>

    API->>API: Ambil proyek
    API->>DB: Notification.objects.create(\n  user=request.user,\n  tipe="engineer_submission",\n  title="Proyek Dikirim ke Engineer",\n  related_project_id=proyek.id\n)
    DB-->>API: Notification tersimpan
    API-->>ProjectsPage: 200 {success: true,\nmessage: "Proyek berhasil dikirim ke Engineer",\ntimestamp: "..."}
    ProjectsPage-->>User: Toast "Proyek berhasil dikirim ke Engineer!"
```

---

## 25. Laporan Tugas PDF per Proyek (dengan Kategori)

```mermaid
sequenceDiagram
    actor User
    participant TaskReport as task_report.html
    participant Browser
    participant API as Django API
    participant DB as Database
    participant PDF as ReportLab PDF Generator

    User->>TaskReport: Klik "Cetak PDF Proyek Ini"\npada kartu proyek tertentu
    TaskReport->>TaskReport: downloadProjectTaskPdf(projectId, projectName)
    TaskReport->>TaskReport: showToast("Mengunduh PDF...", "info")

    TaskReport->>API: GET /api/reports/task-report/{id}/pdf/\nAuthorization: Bearer <token>
    API->>DB: Proyek.objects.prefetch_related\n(pekerjaan__aktivitas).get(id)
    DB-->>API: Proyek + pekerjaan(kategori) + aktivitas

    API->>PDF: _build_task_report_elements([proyek])\n→ Header merah (nama + badge status)\n→ Meta chips (lokasi, tanggal, dll)\n→ 3 stat cards (pekerjaan/aktivitas/progres)\n→ "Tempat Pengumpulan Tugas"\n→ 3 kolom kategori:\n   Implementation (biru)\n   Creation (oranye)\n   Engineering (hijau)\n   + list pekerjaan & aktivitas per kategori
    PDF->>PDF: SimpleDocTemplate.build()\ndraw_header_footer() tiap halaman
    PDF-->>API: PDF bytes di memory

    API-->>Browser: Response application/pdf\nfilename="LaporanTugas_{nama}_{tanggal}.pdf"
    Browser-->>User: File PDF terunduh & bisa dibuka
```

---

## 26. Update Status Task Submission

```mermaid
sequenceDiagram
    actor PM as Project Manager
    participant SubPage as submissions.html
    participant API as Django API
    participant DB as Database
    participant Notif as Notification System

    PM->>SubPage: Buka daftar submission
    SubPage->>API: GET /api/task-submissions/\nAuthorization: Bearer <token>
    API-->>SubPage: List semua submission

    PM->>SubPage: Klik "Setujui" / "Tolak" / "Tinjau"\npada submission tertentu
    SubPage->>API: PATCH /api/task-submissions/{id}/update_status/\nAuthorization: Bearer <token>\n{status: "approved"|"rejected"|"reviewed"}

    API->>DB: submission.status = new_status\nsubmission.save()
    DB-->>API: Submission diperbarui

    alt Status = approved
        API->>DB: Notification.create(\n  recipient=submission.submitted_by,\n  tipe="task_approved",\n  judul="Implementasi Disetujui: {title}"\n)
    else Status = rejected
        API->>DB: Notification.create(\n  recipient=submission.submitted_by,\n  tipe="task_rejected",\n  judul="Implementasi Ditolak: {title}"\n)
    else Status = reviewed
        API->>DB: Notification.create(\n  recipient=submission.submitted_by,\n  tipe="task_reviewed",\n  judul="Implementasi Ditinjau: {title}"\n)
    end

    DB-->>API: Notification tersimpan
    API-->>SubPage: 200 TaskSubmission object terbaru
    SubPage-->>PM: Badge status diperbarui di UI
```
