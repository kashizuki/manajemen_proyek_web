# ============================================================
#  FILE: api/views_export.py
#  Bagian yang relevan dengan "Cetak PDF Proyek Ini"
# ============================================================

from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from .models import Proyek, Pekerjaan, Aktivitas

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer
)
import datetime
import traceback
import logging

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
#  Helper: hitung progres proyek
# ─────────────────────────────────────────────────────────────
def hitung_progres_proyek(proyek):
    """
    Hitung progres proyek berdasarkan % aktivitas yang selesai.
    Return: int (0–100)
    """
    qs = Aktivitas.objects.filter(pekerjaan__proyek=proyek)
    total = qs.count()
    if total == 0:
        return 0
    selesai = qs.filter(selesai=True).count()
    return round((selesai / total) * 100)


# ─────────────────────────────────────────────────────────────
#  Helper: gambar header & footer di setiap halaman PDF
# ─────────────────────────────────────────────────────────────
def draw_header_footer(canvas_obj, doc, title_text, user_name=""):
    """
    Dipanggil oleh SimpleDocTemplate.build() via onFirstPage / onLaterPages.
    Menggambar:
      - Bar biru di atas (PROMANAGE + judul laporan)
      - Bar abu di bawah (tanggal cetak + nama pencetak + nomor halaman)
    """
    canvas_obj.saveState()

    # ── Top bar ──
    canvas_obj.setFillColor(colors.HexColor('#1e3a8a'))
    canvas_obj.rect(
        0, doc.pagesize[1] - 50,
        doc.pagesize[0], 50,
        fill=1, stroke=0
    )
    canvas_obj.setFillColor(colors.white)
    canvas_obj.setFont('Helvetica-Bold', 16)
    canvas_obj.drawString(doc.leftMargin, doc.pagesize[1] - 32, "PROMANAGE")
    canvas_obj.setFont('Helvetica', 11)
    canvas_obj.drawRightString(
        doc.pagesize[0] - doc.rightMargin,
        doc.pagesize[1] - 30,
        title_text
    )

    # ── Bottom bar ──
    canvas_obj.setFillColor(colors.HexColor('#f1f5f9'))
    canvas_obj.rect(0, 0, doc.pagesize[0], 40, fill=1, stroke=0)
    canvas_obj.setFillColor(colors.HexColor('#64748b'))
    canvas_obj.setFont('Helvetica', 8)
    canvas_obj.drawString(
        doc.leftMargin, 20,
        f"Dihasilkan pada: {datetime.datetime.now().strftime('%d %B %Y, %H:%M')}"
    )
    if user_name:
        canvas_obj.drawString(doc.leftMargin, 10, f"Dicetak oleh: {user_name}")
    canvas_obj.drawRightString(
        doc.pagesize[0] - doc.rightMargin, 15,
        f"Halaman {doc.page}"
    )

    # Garis atas footer
    canvas_obj.setStrokeColor(colors.HexColor('#cbd5e1'))
    canvas_obj.setLineWidth(1)
    canvas_obj.line(0, 40, doc.pagesize[0], 40)

    canvas_obj.restoreState()


# ─────────────────────────────────────────────────────────────
#  Metadata kategori (sama dengan frontend)
# ─────────────────────────────────────────────────────────────
KATEGORI_META = {
    'implementation': {
        'label': 'Implementation',
        'desc':  'Hasil implementasi fitur, penerapan kode, atau bukti pengerjaan teknis.',
        'color': colors.HexColor('#2563eb'),   # biru
        'bg':    colors.HexColor('#eff6ff'),
    },
    'creation': {
        'label': 'Creation',
        'desc':  'Karya baru, dokumen perancangan, atau hasil pembuatan awal proyek.',
        'color': colors.HexColor('#d97706'),   # oranye
        'bg':    colors.HexColor('#fffbeb'),
    },
    'engineering': {
        'label': 'Engineering',
        'desc':  'Rekayasa sistem, analisis teknis, dan pengembangan lanjutan.',
        'color': colors.HexColor('#16a34a'),   # hijau
        'bg':    colors.HexColor('#f0fdf4'),
    },
}


# ─────────────────────────────────────────────────────────────
#  Builder: ubah list proyek → list ReportLab elements
# ─────────────────────────────────────────────────────────────
def _build_task_report_elements(projects, styles, user_name):
    """
    Terima list objek Proyek (sudah di-prefetch),
    kembalikan list ReportLab Flowable siap di-build.

    Struktur per proyek:
      1. Header bar merah (nama proyek + badge status)
      2. Baris meta chips (lokasi / tanggal / pelaksana / pembimbing)
      3. 3 stat cards (Pekerjaan / Aktivitas / Progres)
      4. "Tempat Pengumpulan Tugas" header
      5. 3 kolom kategori (Implementation / Creation / Engineering)
         - ikon + badge TERHUBUNG API
         - nama & deskripsi
         - status box berwarna
         - jika ada data: list pekerjaan + setiap aktivitas (✓ / ○)
    """
    elements = []

    # ── Paragraph styles ──
    title_style = ParagraphStyle(
        'TRTitle', parent=styles['Heading1'],
        fontSize=20, textColor=colors.HexColor('#0f172a'),
        spaceAfter=4, alignment=1, fontName='Helvetica-Bold'
    )
    sub_style = ParagraphStyle(
        'TRSub', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#64748b'),
        spaceAfter=20, alignment=1
    )
    proj_name_style = ParagraphStyle(
        'TRProjName', parent=styles['Normal'],
        fontSize=14, fontName='Helvetica-Bold', textColor=colors.white
    )
    normal = ParagraphStyle(
        'TRNorm', parent=styles['Normal'],
        fontSize=9, leading=13, textColor=colors.HexColor('#334155')
    )
    small = ParagraphStyle(
        'TRSmall', parent=styles['Normal'],
        fontSize=8, leading=11, textColor=colors.HexColor('#475569')
    )
    bold = ParagraphStyle(
        'TRBold', parent=styles['Normal'],
        fontSize=9, fontName='Helvetica-Bold', textColor=colors.HexColor('#0f172a')
    )
    label_style = ParagraphStyle(
        'TRLabel', parent=styles['Normal'],
        fontSize=7, fontName='Helvetica-Bold',
        textColor=colors.HexColor('#b91c1c'), leading=10,
        spaceBefore=0, spaceAfter=2
    )

    elements.append(Paragraph("LAPORAN TUGAS", title_style))
    elements.append(Paragraph(
        "Ringkasan aktivitas, pekerjaan, dan progres proyek beserta 3 kategori pengumpulan.",
        sub_style
    ))

    # ── Loop setiap proyek ──
    for p in projects:
        works     = list(p.pekerjaan.prefetch_related('aktivitas').all())
        all_acts  = [a for w in works for a in w.aktivitas.all()]
        total_acts = len(all_acts)
        done_acts  = sum(1 for a in all_acts if a.selesai)
        pct = round(done_acts / total_acts * 100) if total_acts else 0

        # Badge status
        is_selesai  = p.sudah_selesai or p.status == 'Selesai'
        is_tertunda = p.status == 'Tertunda'
        if is_selesai:
            status_label = 'SELESAI'
        elif is_tertunda:
            status_label = 'TERTUNDA'
        else:
            status_label = 'AKTIF'

        # ── 1. Header bar merah ──
        header_tbl = Table(
            [[
                Paragraph(f"<b>{p.nama}</b>", proj_name_style),
                Paragraph(f"<b>{status_label}</b>",
                          ParagraphStyle('Badge', parent=styles['Normal'],
                                         fontSize=9, fontName='Helvetica-Bold',
                                         textColor=colors.white, alignment=2))
            ]],
            colWidths=[400, 90]
        )
        header_tbl.setStyle(TableStyle([
            ('BACKGROUND',   (0, 0), (-1, -1), colors.HexColor('#b91c1c')),
            ('LEFTPADDING',  (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING',   (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING',(0, 0), (-1, -1), 10),
            ('VALIGN',       (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(header_tbl)

        # ── 2. Meta chips ──
        meta_parts = []
        if p.lokasi:
            meta_parts.append(f"Lokasi: {p.lokasi}")
        if p.tanggal_mulai and p.tanggal_selesai:
            meta_parts.append(f"Tanggal: {p.tanggal_mulai} s/d {p.tanggal_selesai}")
        if p.pelaksana:
            meta_parts.append(f"Pelaksana: {p.pelaksana}")
        if p.pengawas:
            meta_parts.append(f"Pembimbing: {p.pengawas}")
        if meta_parts:
            col_w = 530 / len(meta_parts)
            meta_tbl = Table(
                [[Paragraph(m, small) for m in meta_parts]],
                colWidths=[col_w] * len(meta_parts)
            )
            meta_tbl.setStyle(TableStyle([
                ('BACKGROUND',   (0, 0), (-1, -1), colors.HexColor('#fef2f2')),
                ('TOPPADDING',   (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING',(0, 0), (-1, -1), 6),
                ('LEFTPADDING',  (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ]))
            elements.append(meta_tbl)

        # ── 3. Stat cards ──
        val_style = ParagraphStyle(
            'SV', parent=bold,
            fontSize=20, textColor=colors.HexColor('#0f172a'), alignment=1
        )
        stat_data = [
            [Paragraph("PEKERJAAN", label_style),
             Paragraph("AKTIVITAS",  label_style),
             Paragraph("PROGRES",    label_style)],
            [Paragraph(f"<b>{len(works)}</b>",              val_style),
             Paragraph(f"<b>{done_acts}/{total_acts}</b>",  val_style),
             Paragraph(f"<b>{pct}%</b>",                    val_style)],
        ]
        stat_tbl = Table(stat_data, colWidths=[176, 177, 177])
        stat_tbl.setStyle(TableStyle([
            ('BACKGROUND',   (0, 0), (-1, -1), colors.HexColor('#fef2f2')),
            ('GRID',         (0, 0), (-1, -1), 0.5, colors.HexColor('#fecaca')),
            ('ALIGN',        (0, 0), (-1, -1), 'CENTER'),
            ('TOPPADDING',   (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING',(0, 0), (-1, -1), 8),
        ]))
        elements.append(stat_tbl)
        elements.append(Spacer(1, 8))

        # ── 4. "Tempat Pengumpulan Tugas" header ──
        coll_header = Table(
            [[Paragraph("<b>Tempat Pengumpulan Tugas</b>", bold),
              Paragraph("Setiap proyek punya 3 slot kategori pengumpulan.", small)]],
            colWidths=[220, 310]
        )
        coll_header.setStyle(TableStyle([
            ('BACKGROUND',   (0, 0), (-1, -1), colors.HexColor('#fff5f5')),
            ('TOPPADDING',   (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING',(0, 0), (-1, -1), 8),
            ('LEFTPADDING',  (0, 0), (-1, -1), 12),
            ('VALIGN',       (0, 0), (-1, -1), 'MIDDLE'),
            ('LINEABOVE',    (0, 0), (-1,  0), 0.5, colors.HexColor('#fecaca')),
        ]))
        elements.append(coll_header)

        # ── 5. 3 kolom kategori ──
        cat_cells = []
        for key, meta in KATEGORI_META.items():
            cat_works = [w for w in works if w.kategori == key]
            has_data  = len(cat_works) > 0

            # Ikon (kotak warna + huruf pertama kategori)
            ico_tbl = Table(
                [[Paragraph(
                    f"<b>{meta['label'][:1]}</b>",
                    ParagraphStyle('CI', parent=styles['Normal'],
                                   fontSize=14, textColor=colors.white,
                                   alignment=1, fontName='Helvetica-Bold')
                )]],
                colWidths=[28], rowHeights=[28]
            )
            ico_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, 0), meta['color']),
                ('ALIGN',      (0, 0), (0, 0), 'CENTER'),
                ('VALIGN',     (0, 0), (0, 0), 'MIDDLE'),
            ]))

            badge_p = Paragraph(
                "<b>TERHUBUNG API</b>",
                ParagraphStyle('CatBadge', parent=styles['Normal'],
                               fontSize=7, fontName='Helvetica-Bold',
                               textColor=meta['color'])
            )

            # Status box
            if has_data:
                status_txt = (
                    f"<b>STATUS PENGUMPULAN</b><br/>"
                    f"{len(cat_works)} pekerjaan terdaftar di kategori ini.<br/>"
                    f"<font color='#16a34a'>Chek Data tersedia</font>"
                )
            else:
                status_txt = (
                    f"<b>STATUS PENGUMPULAN</b><br/>"
                    f"Data untuk kategori {meta['label'].lower()} akan ditarik "
                    f"secara otomatis dari sistem mitra.<br/>"
                    f"<font color='#94a3b8'>Menunggu sinkronisasi...</font>"
                )
            status_p   = Paragraph(status_txt,
                                   ParagraphStyle('CSB', parent=small, leading=12))
            status_tbl = Table([[status_p]], colWidths=[152])
            status_tbl.setStyle(TableStyle([
                ('BACKGROUND',   (0, 0), (0, 0), meta['bg']),
                ('TOPPADDING',   (0, 0), (0, 0), 8),
                ('BOTTOMPADDING',(0, 0), (0, 0), 8),
                ('LEFTPADDING',  (0, 0), (0, 0), 8),
                ('RIGHTPADDING', (0, 0), (0, 0), 8),
            ]))

            # Susun konten sel
            cell_rows = [
                [ico_tbl, badge_p],
                [Paragraph(f"<b>{meta['label']}</b>",
                            ParagraphStyle('CN', parent=bold, fontSize=11,
                                           textColor=colors.HexColor('#0f172a'))), ''],
                [Paragraph(meta['desc'], small), ''],
                [status_tbl, ''],
            ]

            # Daftar pekerjaan + aktivitas (jika ada)
            if has_data:
                for cw in cat_works:
                    acts     = list(cw.aktivitas.all())
                    act_done = sum(1 for a in acts if a.selesai)
                    cell_rows.append([
                        Paragraph(
                            f"<b>{cw.nama}</b>  "
                            f"<font color='#94a3b8'>{act_done}/{len(acts)} selesai</font>",
                            small
                        ), ''
                    ])
                    for act in acts:
                        chk = "Chek" if act.selesai else "O"
                        clr = "#16a34a" if act.selesai else "#94a3b8"
                        txt = (
                            f"<font color='{clr}'>{chk}</font>  {act.nama}"
                            + (f"  <font color='#94a3b8'>— {act.pelaksana}</font>"
                               if act.pelaksana else "")
                        )
                        cell_rows.append([
                            Paragraph(txt,
                                      ParagraphStyle('AI', parent=small, leftIndent=10)),
                            ''
                        ])

            # Inner table per kategori (2 kolom: 30 ikon | 130 teks)
            inner = Table(cell_rows, colWidths=[30, 130])
            # SPAN baris 1,2,3 (kolom ke-2 gabung ke kolom ke-1)
            span_cmds = [
                ('SPAN',         (0, 1), (1, 1)),
                ('SPAN',         (0, 2), (1, 2)),
                ('SPAN',         (0, 3), (1, 3)),
                ('VALIGN',       (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING',   (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING',(0, 0), (-1, -1), 3),
                ('LEFTPADDING',  (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ]
            # SPAN baris pekerjaan & aktivitas jika ada
            if has_data:
                row_offset = 4
                for cw in cat_works:
                    # baris nama pekerjaan
                    span_cmds.append(('SPAN', (0, row_offset), (1, row_offset)))
                    row_offset += 1
                    # baris setiap aktivitas
                    for _ in cw.aktivitas.all():
                        span_cmds.append(('SPAN', (0, row_offset), (1, row_offset)))
                        row_offset += 1

            inner.setStyle(TableStyle(span_cmds))
            cat_cells.append(inner)

        # Grid 3 kolom
        cat_grid = Table([cat_cells], colWidths=[176, 177, 177])
        cat_grid.setStyle(TableStyle([
            ('GRID',         (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('VALIGN',       (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING',   (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING',(0, 0), (-1, -1), 10),
            ('LEFTPADDING',  (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(cat_grid)
        elements.append(Spacer(1, 24))

    return elements


# ─────────────────────────────────────────────────────────────
#  VIEW: Download PDF satu proyek
#  URL: GET /api/reports/task-report/<project_id>/pdf/
# ─────────────────────────────────────────────────────────────
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_task_report_project_pdf(request, project_id):
    """
    Export laporan tugas SATU proyek ke PDF.
    PDF memuat header proyek, 3 stat, dan 3 kolom kategori lengkap
    dengan daftar pekerjaan & aktivitas per kategori.

    Path param : project_id  (str, primary key Proyek)
    Header     : Authorization: Bearer <token>
    Response   : application/pdf  (file download)
    """
    try:
        # Ambil proyek beserta pekerjaan & aktivitas sekaligus (1 query)
        project = Proyek.objects.prefetch_related(
            'pekerjaan__aktivitas'
        ).get(id=project_id)

        # Siapkan response HTTP
        response = HttpResponse(content_type='application/pdf')
        safe_name = project.nama.replace(' ', '_')[:30]
        response['Content-Disposition'] = (
            f'attachment; filename="LaporanTugas_{safe_name}'
            f'_{datetime.date.today()}.pdf"'
        )

        # Build dokumen
        doc = SimpleDocTemplate(
            response, pagesize=letter,
            rightMargin=40, leftMargin=40,
            topMargin=70, bottomMargin=60
        )
        styles   = getSampleStyleSheet()
        elements = _build_task_report_elements(
            [project], styles, request.user.nama
        )

        title_header = f"LAPORAN TUGAS — {project.nama[:20]}"
        doc.build(
            elements,
            onFirstPage=lambda c, d: draw_header_footer(
                c, d, title_header, request.user.nama
            ),
            onLaterPages=lambda c, d: draw_header_footer(
                c, d, title_header, request.user.nama
            ),
        )
        return response

    except Proyek.DoesNotExist:
        return HttpResponse("Proyek tidak ditemukan", status=404)
    except Exception as e:
        logger.error(f"export_task_report_project_pdf error: {e}")
        logger.error(traceback.format_exc())
        return HttpResponse(f"Gagal membuat PDF: {e}", status=500)


# ─────────────────────────────────────────────────────────────
#  VIEW: Download PDF semua proyek
#  URL: GET /api/reports/task-report/pdf/
# ─────────────────────────────────────────────────────────────
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_task_report_pdf(request):
    """
    Export laporan tugas SEMUA proyek ke satu file PDF.

    Header   : Authorization: Bearer <token>
    Response : application/pdf  (file download)
    """
    try:
        projects = list(
            Proyek.objects.prefetch_related('pekerjaan__aktivitas').all()
        )
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = (
            f'attachment; filename="LaporanTugas_{datetime.date.today()}.pdf"'
        )
        doc = SimpleDocTemplate(
            response, pagesize=letter,
            rightMargin=40, leftMargin=40,
            topMargin=70, bottomMargin=60
        )
        styles   = getSampleStyleSheet()
        elements = _build_task_report_elements(
            projects, styles, request.user.nama
        )
        doc.build(
            elements,
            onFirstPage=lambda c, d: draw_header_footer(
                c, d, "LAPORAN TUGAS", request.user.nama
            ),
            onLaterPages=lambda c, d: draw_header_footer(
                c, d, "LAPORAN TUGAS", request.user.nama
            ),
        )
        return response

    except Exception as e:
        logger.error(f"export_task_report_pdf error: {e}")
        logger.error(traceback.format_exc())
        return HttpResponse(f"Gagal membuat PDF: {e}", status=500)
