# ============================================================
#  FILE: api/models.py
#  Bagian yang relevan dengan "Cetak PDF Proyek Ini"
#  (field-field yang dibaca oleh _build_task_report_elements)
# ============================================================

from django.db import models
import uuid


class Proyek(models.Model):
    """
    Field yang DIBACA oleh PDF generator:
      - id              : dipakai sebagai URL param
      - nama            : judul header PDF
      - deskripsi       : (opsional) subtitle
      - lokasi          : meta chip
      - tanggal_mulai   : meta chip
      - tanggal_selesai : meta chip
      - pelaksana       : meta chip
      - pengawas        : meta chip "Pembimbing"
      - status          : badge AKTIF / SELESAI / TERTUNDA
      - sudah_selesai   : boolean fallback untuk status
      - pekerjaan       : related manager → prefetch_related('pekerjaan__aktivitas')
    """

    STATUS_PILIHAN = [
        ('Aktif',    'Aktif'),
        ('Selesai',  'Selesai'),
        ('Tertunda', 'Tertunda'),
    ]

    id              = models.CharField(primary_key=True, max_length=50, editable=False)
    nama            = models.CharField(max_length=255)
    deskripsi       = models.TextField()
    lokasi          = models.CharField(max_length=255)
    tanggal_mulai   = models.DateField()
    tanggal_selesai = models.DateField()
    pelaksana       = models.CharField(max_length=255)
    pengawas        = models.CharField(max_length=255)
    status          = models.CharField(max_length=20, choices=STATUS_PILIHAN, default='Aktif')
    sudah_selesai   = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.id:
            self.id = uuid.uuid4().hex
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'proyek'

    def __str__(self):
        return self.nama


class Pekerjaan(models.Model):
    """
    Field yang DIBACA oleh PDF generator:
      - id       : (referensi)
      - proyek   : FK ke Proyek
      - nama     : ditampilkan per kategori
      - kategori : 'implementation' | 'creation' | 'engineering'
                   → menentukan kolom mana pekerjaan ini masuk
      - aktivitas: related manager
    """

    KATEGORI_PILIHAN = [
        ('engineering',    'Engineering'),
        ('creation',       'Creation'),
        ('implementation', 'Implementation'),
    ]

    id       = models.CharField(primary_key=True, max_length=50, editable=False)
    proyek   = models.ForeignKey(Proyek, on_delete=models.CASCADE, related_name='pekerjaan')
    nama     = models.CharField(max_length=255)
    kategori = models.CharField(
        max_length=20, choices=KATEGORI_PILIHAN, default='engineering'
    )
    # ... field lain (deskripsi, lokasi, tanggal_mulai, tanggal_selesai, pelaksana, pengawas)

    def save(self, *args, **kwargs):
        if not self.id:
            self.id = uuid.uuid4().hex
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'pekerjaan'

    def __str__(self):
        return self.nama


class Aktivitas(models.Model):
    """
    Field yang DIBACA oleh PDF generator:
      - id                : (referensi)
      - pekerjaan         : FK ke Pekerjaan
      - nama              : ditampilkan di baris aktivitas (✓ / ○  nama)
      - pelaksana         : ditampilkan di sebelah nama
      - selesai           : Boolean → simbol ✓ (hijau) atau ○ (abu)
      - waktu_pelaksanaan : (tidak ditampilkan di PDF laporan tugas, tapi ada)
    """

    id                = models.CharField(primary_key=True, max_length=50, editable=False)
    pekerjaan         = models.ForeignKey(Pekerjaan, on_delete=models.CASCADE, related_name='aktivitas')
    nama              = models.CharField(max_length=255)
    waktu_pelaksanaan = models.CharField(max_length=255)
    pelaksana         = models.CharField(max_length=255)
    selesai           = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.id:
            self.id = uuid.uuid4().hex
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'aktivitas'

    def __str__(self):
        return self.nama
