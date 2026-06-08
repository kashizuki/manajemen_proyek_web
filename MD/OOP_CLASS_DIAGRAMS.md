# OOP Class Diagram Fitur Interaktif ProManage

Dokumen ini merangkum class OOP dari fitur yang bisa diinteraksikan user berdasarkan kode di folder ini (`backend/api` dan `backend/users`).

## 1) Autentikasi (Register, Login, JWT)

```mermaid
classDiagram
    class User {
      +UUID id
      +string email
      +string nim
      +string nama
      +Image profile_picture
      +bool is_active
      +bool is_staff
      +set_password()
      +check_password()
    }

    class UserManager {
      +create_user(email, nim, nama, password)
      +create_superuser(email, nim, nama, password)
    }

    class RegisterSerializer {
      +create(validated_data)
    }

    class LoginSerializer {
      +email
      +password
    }

    class RegisterView {
      +create(request)
    }

    class LoginView {
      +post(request)
    }

    class generate_jwt {
      +generate_jwt(user)
    }

    UserManager --> User : creates
    RegisterSerializer --> User : create_user()
    RegisterView --> RegisterSerializer
    LoginView --> LoginSerializer
    LoginView --> User : authenticate
    RegisterView --> generate_jwt
    LoginView --> generate_jwt
```

## 2) Profil User (Lihat & Update Profil)

```mermaid
classDiagram
    class User {
      +id
      +nama
      +email
      +nim
      +profile_picture
    }

    class UserSerializer {
      +get_profile_picture_url(obj)
    }

    class UserViewSet {
      +get_queryset()
      +me(request)
      +update_profile(request)
    }

    UserViewSet --> UserSerializer : serialize/update
    UserViewSet --> User : current user
```

## 3) Manajemen Proyek

```mermaid
classDiagram
    class Proyek {
      +string id
      +string nama
      +text deskripsi
      +string lokasi
      +date tanggal_mulai
      +date tanggal_selesai
      +string pelaksana
      +string pengawas
      +string status
      +bool sudah_selesai
      +save()
    }

    class ProyekSerializer {
      +get_progres(obj)
    }

    class ProyekCreateSerializer {
      +validate(data)
      +create(validated_data)
      +_parse_date(value)
    }

    class ProyekViewSet {
      +get_queryset()
      +create(request)
      +tutup(request, pk)
      +ubah_nama(request, pk)
    }

    ProyekViewSet --> ProyekCreateSerializer : create
    ProyekViewSet --> ProyekSerializer : response
    ProyekCreateSerializer --> Proyek : instantiate
```

## 4) Manajemen Pekerjaan (Work)

```mermaid
classDiagram
    class Pekerjaan {
      +string id
      +string nama
      +text deskripsi
      +string lokasi
      +date tanggal_mulai
      +date tanggal_selesai
      +string pelaksana
      +string pengawas
      +string kategori
      +save()
    }

    class Proyek {
      +id
      +nama
    }

    class PekerjaanSerializer {
      +get_progres(obj)
    }

    class PekerjaanCreateSerializer {
      +validate(data)
      +create(validated_data)
      +_parse_date(value)
    }

    class PekerjaanViewSet {
      +get_queryset()
      +create(request)
      +ubah_nama(request, pk)
      +berdasarkan_proyek(request)
    }

    Proyek "1" --> "*" Pekerjaan : has
    PekerjaanViewSet --> PekerjaanCreateSerializer : create
    PekerjaanViewSet --> PekerjaanSerializer : response
    PekerjaanCreateSerializer --> Proyek : find by id_proyek
```

## 5) Manajemen Aktivitas + Bukti File

```mermaid
classDiagram
    class Aktivitas {
      +string id
      +string nama
      +string waktu_pelaksanaan
      +string pelaksana
      +bool selesai
      +text evaluasi
      +text rencana_tambahan
      +save()
    }

    class BuktiAktivitas {
      +UUID id
      +File file
      +int ukuran_file
      +datetime diunggah_pada
    }

    class AktivitasSerializer {
      +get_bukti_urls(obj)
      +_proses_bukti(aktivitas, bukti_data)
      +create(validated_data)
      +update(instance, validated_data)
    }

    class BuktiAktivitasSerializer {
      +get_file_url(obj)
    }

    class AktivitasViewSet {
      +create(request)
      +toggle_selesai(request, pk)
      +berdasarkan_pekerjaan(request)
      +hapus_bukti(request, pk)
    }

    class BuktiAktivitasViewSet {
      +get_queryset()
    }

    Aktivitas "1" --> "*" BuktiAktivitas : has
    AktivitasViewSet --> AktivitasSerializer : create/update
    AktivitasSerializer --> BuktiAktivitas : create evidence
    BuktiAktivitasViewSet --> BuktiAktivitasSerializer
```

## 6) Dashboard & Ringkasan Analitik

```mermaid
classDiagram
    class ProyekViewSet {
      +ringkasan(request)
      +dashboard_stats(request)
    }

    class Proyek {
      +status
      +sudah_selesai
    }

    class Pekerjaan {
      +kategori
    }

    class Aktivitas {
      +selesai
    }

    ProyekViewSet --> Proyek : aggregate count/status
    ProyekViewSet --> Pekerjaan : aggregate category
    ProyekViewSet --> Aktivitas : aggregate progress
```

## 7) Export Laporan (PDF/Excel)

```mermaid
classDiagram
    class ExportReportController {
      +export_project_excel(request, project_id)
      +export_project_pdf(request, project_id)
      +export_all_excel(request)
      +export_all_pdf(request)
      +hitung_progres_proyek(proyek)
    }

    class Proyek
    class Pekerjaan
    class Aktivitas

    ExportReportController --> Proyek : query report data
    ExportReportController --> Pekerjaan : query report data
    ExportReportController --> Aktivitas : query report data
```

