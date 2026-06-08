# ============================================================
#  FILE: api/urls.py
#  Bagian yang relevan dengan "Cetak PDF Proyek Ini"
# ============================================================

from django.urls import path
from .views_export import (
    export_task_report_pdf,           # semua proyek
    export_task_report_project_pdf,   # satu proyek  ← yang dipakai tombol
)

# Tambahkan ke dalam urlpatterns yang sudah ada:
urlpatterns_tambahan = [

    # ── Laporan Tugas PDF (dengan 3 kategori) ──────────────────

    # 1. Download PDF SEMUA proyek
    #    Dipanggil oleh tombol "Cetak PDF" di halaman utama laporan tugas
    path(
        'api/reports/task-report/pdf/',
        export_task_report_pdf,
        name='export_task_report_pdf'
    ),

    # 2. Download PDF SATU proyek  ← INI yang dipakai tombol "Cetak PDF Proyek Ini"
    #    project_id = primary key Proyek (string UUID hex, contoh: "abc123def456...")
    path(
        'api/reports/task-report/<str:project_id>/pdf/',
        export_task_report_project_pdf,
        name='export_task_report_project_pdf'
    ),
]

# ─────────────────────────────────────────────────────────────
#  Contoh lengkap urlpatterns di urls.py yang sudah ada:
# ─────────────────────────────────────────────────────────────
#
# urlpatterns = [
#     ...
#     # Export lama (tetap ada, tidak dihapus)
#     path('api/reports/all/pdf/',                    export_all_pdf,           name='export_all_pdf'),
#     path('api/reports/all/excel/',                  export_all_excel,         name='export_all_excel'),
#     path('api/reports/project/<str:project_id>/excel/', export_project_excel, name='export_project_excel'),
#     path('api/reports/project/<str:project_id>/pdf/',   export_project_pdf,   name='export_pdf'),
#
#     # ↓ TAMBAHAN BARU — Laporan Tugas dengan 3 Kategori ↓
#     path('api/reports/task-report/pdf/',                    export_task_report_pdf,         name='export_task_report_pdf'),
#     path('api/reports/task-report/<str:project_id>/pdf/',   export_task_report_project_pdf, name='export_task_report_project_pdf'),
#     ...
# ]
