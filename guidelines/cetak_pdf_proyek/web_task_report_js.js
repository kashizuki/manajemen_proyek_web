/**
 * ============================================================
 *  WEB — Kode JS di templates/task_report.html
 *  Bagian yang relevan dengan "Cetak PDF Proyek Ini"
 * ============================================================
 */

// ─────────────────────────────────────────────────────────────
//  1. Tombol di setiap project card (dirender oleh projectCardHtml)
// ─────────────────────────────────────────────────────────────
//
// Di dalam fungsi projectCardHtml(p), tepat setelah pcoll-grid:
//
//   <!-- Footer: tombol download PDF per proyek -->
//   <div style="padding:12px 16px; border-top:1px solid #f1f5f9;
//               display:flex; align-items:center; justify-content:space-between;
//               gap:10px; flex-wrap:wrap;">
//     <p style="font-size:11px; color:#94a3b8; margin:0;">
//       Unduh laporan kategori proyek ini dalam format PDF
//     </p>
//     <button
//       onclick="downloadProjectTaskPdf('${esc(String(p.id))}', '${esc(p.nama).replace(/'/g, "\\'")}')"
//       style="display:inline-flex; align-items:center; gap:6px;
//              background:#b91c1c; color:#fff; font-weight:700; font-size:12px;
//              padding:8px 16px; border-radius:10px; border:none; cursor:pointer;
//              box-shadow:0 4px 12px rgba(185,28,28,.25); transition:background .15s;"
//       onmouseover="this.style.background='#991b1b'"
//       onmouseout="this.style.background='#b91c1c'"
//     >
//       <i data-lucide="file-down" style="width:14px;height:14px;"></i>
//       Cetak PDF Proyek Ini
//     </button>
//   </div>


// ─────────────────────────────────────────────────────────────
//  2. Fungsi download PDF per proyek
// ─────────────────────────────────────────────────────────────
async function downloadProjectTaskPdf(projectId, projectName) {
  try {
    // Tampilkan toast loading
    showToast(`Mengunduh PDF "${projectName}"...`, 'info');

    // Request ke endpoint Django
    const r = await fetch(`/api/reports/task-report/${projectId}/pdf/`, {
      headers: {
        'Authorization': `Bearer ${getToken()}`
      }
    });

    if (!r.ok) throw new Error(`HTTP ${r.status}`);

    // Konversi response ke Blob lalu trigger download
    const blob = await r.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href     = url;

    // Nama file: LaporanTugas_NamaProyek_2026-06-07.pdf
    const safeName = projectName
      .replace(/[^a-zA-Z0-9]/g, '_')
      .substring(0, 20);
    const dateStr  = new Date().toISOString().split('T')[0];
    a.download = `laporan-tugas-${safeName}-${dateStr}.pdf`;

    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    showToast('PDF berhasil diunduh!', 'success');

  } catch (err) {
    console.error('[downloadProjectTaskPdf]', err);
    showToast('Gagal mengunduh PDF proyek', 'error');
  }
}


// ─────────────────────────────────────────────────────────────
//  3. Fungsi download PDF SEMUA proyek (tombol di atas halaman)
// ─────────────────────────────────────────────────────────────
async function downloadReportPdf() {
  try {
    showToast('Mengunduh PDF semua proyek...', 'info');

    const r = await fetch('/api/reports/task-report/pdf/', {
      headers: { 'Authorization': `Bearer ${getToken()}` }
    });

    if (!r.ok) throw new Error(`HTTP ${r.status}`);

    const blob    = await r.blob();
    const a       = document.createElement('a');
    a.href        = URL.createObjectURL(blob);
    a.download    = `laporan-tugas-${new Date().toISOString().split('T')[0]}.pdf`;
    a.click();

    showToast('PDF berhasil diunduh!', 'success');

  } catch {
    showToast('Gagal mengunduh PDF', 'error');
  }
}


// ─────────────────────────────────────────────────────────────
//  4. Helper getToken() — sudah ada di base.html, ini referensi
// ─────────────────────────────────────────────────────────────
function getToken() {
  return localStorage.getItem('access_token') || '';
}
