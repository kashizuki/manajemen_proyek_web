import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'api_service.dart';
import 'cetak_pdf_button.dart';

// ─────────────────────────────────────────────────────────────
//  Model sederhana
// ─────────────────────────────────────────────────────────────
class _Aktivitas {
  final String id, nama, pelaksana, waktuPelaksanaan;
  final bool selesai;
  _Aktivitas({
    required this.id, required this.nama,
    required this.pelaksana, required this.waktuPelaksanaan,
    required this.selesai,
  });
  factory _Aktivitas.fromJson(Map j) => _Aktivitas(
    id: j['id'] ?? '',
    nama: j['nama'] ?? '',
    pelaksana: j['pelaksana'] ?? '',
    waktuPelaksanaan: j['waktu_pelaksanaan'] ?? '',
    selesai: j['selesai'] ?? false,
  );
}

class _Pekerjaan {
  final String id, nama, kategori;
  final List<_Aktivitas> aktivitas;
  _Pekerjaan({
    required this.id, required this.nama,
    required this.kategori, required this.aktivitas,
  });
  factory _Pekerjaan.fromJson(Map j) => _Pekerjaan(
    id: j['id'] ?? '',
    nama: j['nama'] ?? '',
    kategori: j['kategori'] ?? 'engineering',
    aktivitas: (j['aktivitas'] as List? ?? [])
        .map((a) => _Aktivitas.fromJson(a))
        .toList(),
  );
}

class _Proyek {
  final String id, nama, deskripsi, lokasi, pelaksana, pengawas,
      tanggalMulai, tanggalSelesai, status;
  final bool sudahSelesai;
  final List<_Pekerjaan> pekerjaan;

  _Proyek({
    required this.id, required this.nama, required this.deskripsi,
    required this.lokasi, required this.pelaksana, required this.pengawas,
    required this.tanggalMulai, required this.tanggalSelesai,
    required this.status, required this.sudahSelesai,
    required this.pekerjaan,
  });

  factory _Proyek.fromJson(Map j) => _Proyek(
    id: j['id'] ?? '',
    nama: j['nama'] ?? '',
    deskripsi: j['deskripsi'] ?? '',
    lokasi: j['lokasi'] ?? '',
    pelaksana: j['pelaksana'] ?? '',
    pengawas: j['pengawas'] ?? '',
    tanggalMulai: j['tanggal_mulai'] ?? '',
    tanggalSelesai: j['tanggal_selesai'] ?? '',
    status: j['status'] ?? 'Aktif',
    sudahSelesai: j['sudah_selesai'] ?? false,
    pekerjaan: (j['pekerjaan'] as List? ?? [])
        .map((w) => _Pekerjaan.fromJson(w))
        .toList(),
  );

  int get totalAktivitas =>
      pekerjaan.fold(0, (s, w) => s + w.aktivitas.length);
  int get selesaiAktivitas =>
      pekerjaan.fold(0, (s, w) => s + w.aktivitas.where((a) => a.selesai).length);
  int get progres =>
      totalAktivitas == 0 ? 0 : (selesaiAktivitas / totalAktivitas * 100).round();

  List<_Pekerjaan> pekerjaanByKategori(String key) =>
      pekerjaan.where((w) => w.kategori == key).toList();
}

// ─────────────────────────────────────────────────────────────
//  Konstanta kategori
// ─────────────────────────────────────────────────────────────
const _kKategori = [
  {
    'key': 'implementation',
    'label': 'Implementation',
    'desc': 'Hasil implementasi fitur, penerapan kode, atau bukti pengerjaan teknis.',
    'color': Color(0xFF2563EB),
    'bg': Color(0xFFEFF6FF),
    'icon': Icons.code,
  },
  {
    'key': 'creation',
    'label': 'Creation',
    'desc': 'Karya baru, dokumen perancangan, atau hasil pembuatan awal proyek.',
    'color': Color(0xFFD97706),
    'bg': Color(0xFFFFFBEB),
    'icon': Icons.edit_outlined,
  },
  {
    'key': 'engineering',
    'label': 'Engineering',
    'desc': 'Rekayasa sistem, analisis teknis, dan pengembangan lanjutan.',
    'color': Color(0xFF16A34A),
    'bg': Color(0xFFF0FDF4),
    'icon': Icons.settings_outlined,
  },
];

// ─────────────────────────────────────────────────────────────
//  Screen Laporan Tugas — Flutter
// ─────────────────────────────────────────────────────────────
class TaskReportScreen extends StatefulWidget {
  const TaskReportScreen({super.key});

  @override
  State<TaskReportScreen> createState() => _TaskReportScreenState();
}

class _TaskReportScreenState extends State<TaskReportScreen> {
  List<_Proyek> _projects = [];
  bool _loading = true;
  String? _error;
  String _token = '';

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString('access_token') ?? '';

    try {
      final res = await http.get(
        Uri.parse('$kBaseUrl/api/proyek/'),
        headers: {'Authorization': 'Bearer $_token'},
      );
      if (res.statusCode != 200) throw Exception('HTTP ${res.statusCode}');
      final List data = jsonDecode(res.body);

      // Ambil detail setiap proyek (untuk data aktivitas nested)
      final List<_Proyek> details = [];
      for (final p in data) {
        final det = await http.get(
          Uri.parse('$kBaseUrl/api/proyek/${p['id']}/'),
          headers: {'Authorization': 'Bearer $_token'},
        );
        if (det.statusCode == 200) {
          details.add(_Proyek.fromJson(jsonDecode(det.body)));
        }
      }

      setState(() {
        _projects = details;
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8FAFC),
      appBar: AppBar(
        backgroundColor: Colors.white,
        elevation: 0,
        surfaceTintColor: Colors.white,
        title: const Text(
          'Laporan Tugas',
          style: TextStyle(
            color: Color(0xFF0F172A),
            fontWeight: FontWeight.w900,
            fontSize: 18,
          ),
        ),
        actions: [
          if (!_loading && _error == null)
            Padding(
              padding: const EdgeInsets.only(right: 12),
              child: CetakPdfSemuaButton(token: _token),
            ),
        ],
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(1),
          child: Container(height: 1, color: const Color(0xFFE2E8F0)),
        ),
      ),
      body: _buildBody(),
    );
  }

  Widget _buildBody() {
    if (_loading) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            CircularProgressIndicator(color: Color(0xFFB91C1C)),
            SizedBox(height: 12),
            Text('Memuat laporan...', style: TextStyle(color: Color(0xFF94A3B8))),
          ],
        ),
      );
    }

    if (_error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, color: Color(0xFFB91C1C), size: 48),
            const SizedBox(height: 12),
            Text(_error!, textAlign: TextAlign.center,
                style: const TextStyle(color: Color(0xFF64748B))),
            const SizedBox(height: 16),
            ElevatedButton.icon(
              onPressed: _loadData,
              icon: const Icon(Icons.refresh),
              label: const Text('Coba Lagi'),
              style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFFB91C1C)),
            ),
          ],
        ),
      );
    }

    if (_projects.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.inbox_outlined,
                size: 64, color: Colors.grey.shade300),
            const SizedBox(height: 12),
            const Text('Belum ada proyek',
                style: TextStyle(
                    color: Color(0xFF94A3B8),
                    fontWeight: FontWeight.w600,
                    fontSize: 16)),
          ],
        ),
      );
    }

    return RefreshIndicator(
      color: const Color(0xFFB91C1C),
      onRefresh: _loadData,
      child: ListView.builder(
        padding: const EdgeInsets.all(16),
        itemCount: _projects.length,
        itemBuilder: (ctx, i) => _ProjectCard(
          project: _projects[i],
          token: _token,
        ),
      ),
    );
  }
}

// ─────────────────────────────────────────────────────────────
//  Project Card
// ─────────────────────────────────────────────────────────────
class _ProjectCard extends StatelessWidget {
  final _Proyek project;
  final String token;
  const _ProjectCard({required this.project, required this.token});

  @override
  Widget build(BuildContext context) {
    final isSelesai = project.sudahSelesai || project.status == 'Selesai';
    final isTertunda = project.status == 'Tertunda';
    final badgeColor = isSelesai
        ? const Color(0xFF1D4ED8)
        : isTertunda
            ? const Color(0xFF854D0E)
            : const Color(0xFF166534);
    final badgeBg = isSelesai
        ? const Color(0xFFDBEAFE)
        : isTertunda
            ? const Color(0xFFFEF9C3)
            : const Color(0xFFDCFCE7);
    final badgeLabel =
        isSelesai ? 'SELESAI' : isTertunda ? 'TERTUNDA' : 'AKTIF';

    return Container(
      margin: const EdgeInsets.only(bottom: 20),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: const Color(0xFFE8EDF2)),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 12,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // ── Header ──
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 10),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: 46, height: 46,
                  decoration: BoxDecoration(
                    color: const Color(0xFFB91C1C),
                    borderRadius: BorderRadius.circular(13),
                  ),
                  child: const Icon(Icons.folder_open_outlined,
                      color: Colors.white, size: 22),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(project.nama,
                          style: const TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.w800,
                              color: Color(0xFF0F172A))),
                      if (project.deskripsi.isNotEmpty)
                        Text(project.deskripsi,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(
                                fontSize: 12, color: Color(0xFF64748B))),
                    ],
                  ),
                ),
                const SizedBox(width: 8),
                Container(
                  padding: const EdgeInsets.symmetric(
                      horizontal: 10, vertical: 4),
                  decoration: BoxDecoration(
                    color: badgeBg,
                    borderRadius: BorderRadius.circular(999),
                  ),
                  child: Text(badgeLabel,
                      style: TextStyle(
                          fontSize: 10,
                          fontWeight: FontWeight.w800,
                          color: badgeColor,
                          letterSpacing: 0.5)),
                ),
              ],
            ),
          ),

          // ── Meta chips ──
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
            child: Wrap(
              spacing: 6, runSpacing: 6,
              children: [
                if (project.lokasi.isNotEmpty)
                  _MetaChip(icon: Icons.location_on_outlined, label: project.lokasi),
                if (project.tanggalMulai.isNotEmpty)
                  _MetaChip(
                      icon: Icons.calendar_today_outlined,
                      label: '${project.tanggalMulai} s/d ${project.tanggalSelesai}'),
                if (project.pelaksana.isNotEmpty)
                  _MetaChip(icon: Icons.group_outlined, label: project.pelaksana),
                if (project.pengawas.isNotEmpty)
                  _MetaChip(
                      icon: Icons.verified_user_outlined,
                      label: 'Pembimbing: ${project.pengawas}'),
              ],
            ),
          ),

          const Divider(height: 1, color: Color(0xFFF1F5F9)),

          // ── 3 Stat Cards ──
          Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                _StatCard(label: 'PEKERJAAN', value: '${project.pekerjaan.length}'),
                const SizedBox(width: 10),
                _StatCard(
                    label: 'AKTIVITAS',
                    value: '${project.selesaiAktivitas}/${project.totalAktivitas}'),
                const SizedBox(width: 10),
                _StatCard(label: 'PROGRES', value: '${project.progres}%'),
              ],
            ),
          ),

          const Divider(height: 1, color: Color(0xFFF1F5F9)),

          // ── Tempat Pengumpulan Tugas header ──
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
            child: Row(
              children: [
                Container(
                  width: 30, height: 30,
                  decoration: BoxDecoration(
                    color: const Color(0xFFFEF2F2),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: const Icon(Icons.upload_outlined,
                      color: Color(0xFFB91C1C), size: 16),
                ),
                const SizedBox(width: 10),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: const [
                    Text('Tempat Pengumpulan Tugas',
                        style: TextStyle(
                            fontSize: 13,
                            fontWeight: FontWeight.w700,
                            color: Color(0xFF0F172A))),
                    Text('Setiap proyek punya 3 slot kategori.',
                        style: TextStyle(
                            fontSize: 11, color: Color(0xFF94A3B8))),
                  ],
                ),
              ],
            ),
          ),

          // ── 3 Kategori ──
          ..._kKategori.map((cat) => _KategoriTile(
                project: project,
                katKey: cat['key'] as String,
                katLabel: cat['label'] as String,
                katDesc: cat['desc'] as String,
                color: cat['color'] as Color,
                bg: cat['bg'] as Color,
                icon: cat['icon'] as IconData,
              )),

          // ── Footer: Tombol Cetak PDF ──
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 4, 16, 16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Unduh laporan kategori proyek ini dalam format PDF',
                  style: TextStyle(fontSize: 11, color: Color(0xFF94A3B8)),
                ),
                const SizedBox(height: 8),
                CetakPdfProyekButton(
                  projectId: project.id,
                  projectName: project.nama,
                  token: token,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

// ─────────────────────────────────────────────────────────────
//  Kategori Tile — accordion expandable
// ─────────────────────────────────────────────────────────────
class _KategoriTile extends StatefulWidget {
  final _Proyek project;
  final String katKey, katLabel, katDesc;
  final Color color, bg;
  final IconData icon;

  const _KategoriTile({
    required this.project, required this.katKey,
    required this.katLabel, required this.katDesc,
    required this.color, required this.bg, required this.icon,
  });

  @override
  State<_KategoriTile> createState() => _KategoriTileState();
}

class _KategoriTileState extends State<_KategoriTile> {
  bool _expanded = false;

  @override
  Widget build(BuildContext context) {
    final works = widget.project.pekerjaanByKategori(widget.katKey);
    final hasData = works.isNotEmpty;

    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
      decoration: BoxDecoration(
        color: const Color(0xFFF8FAFC),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFFE2E8F0)),
      ),
      child: Column(
        children: [
          // Header row (tap to expand)
          InkWell(
            onTap: () => setState(() => _expanded = !_expanded),
            borderRadius: BorderRadius.circular(12),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
              child: Row(
                children: [
                  Container(
                    width: 36, height: 36,
                    decoration: BoxDecoration(
                      color: widget.color,
                      borderRadius: BorderRadius.circular(9),
                    ),
                    child: Icon(widget.icon, color: Colors.white, size: 18),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(widget.katLabel,
                            style: const TextStyle(
                                fontSize: 14,
                                fontWeight: FontWeight.w800,
                                color: Color(0xFF0F172A))),
                        Container(
                          margin: const EdgeInsets.only(top: 3),
                          padding: const EdgeInsets.symmetric(
                              horizontal: 7, vertical: 2),
                          decoration: BoxDecoration(
                            color: widget.color.withOpacity(0.12),
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: Text('TERHUBUNG API',
                              style: TextStyle(
                                  fontSize: 9,
                                  fontWeight: FontWeight.w800,
                                  color: widget.color,
                                  letterSpacing: 0.4)),
                        ),
                      ],
                    ),
                  ),
                  Icon(
                    _expanded
                        ? Icons.keyboard_arrow_up_rounded
                        : Icons.keyboard_arrow_down_rounded,
                    color: const Color(0xFF94A3B8),
                    size: 20,
                  ),
                ],
              ),
            ),
          ),

          // Expandable body
          if (_expanded) ...[
            const Divider(height: 1, color: Color(0xFFE2E8F0)),
            Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(widget.katDesc,
                      style: const TextStyle(
                          fontSize: 12, color: Color(0xFF64748B),
                          height: 1.5)),
                  const SizedBox(height: 10),
                  // Status Box
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: widget.bg,
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(
                        color: widget.color.withOpacity(0.3),
                      ),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('STATUS PENGUMPULAN',
                            style: TextStyle(
                                fontSize: 10,
                                fontWeight: FontWeight.w800,
                                color: Color(0xFF334155),
                                letterSpacing: 0.5)),
                        const SizedBox(height: 5),
                        if (hasData) ...[
                          Text(
                            '${works.length} pekerjaan terdaftar di kategori ini.',
                            style: const TextStyle(
                                fontSize: 12, color: Color(0xFF64748B),
                                height: 1.4),
                          ),
                          const SizedBox(height: 6),
                          Row(
                            children: [
                              Icon(Icons.check_circle_outline,
                                  size: 14,
                                  color: const Color(0xFF16A34A)),
                              const SizedBox(width: 5),
                              const Text('Data tersedia',
                                  style: TextStyle(
                                      fontSize: 12,
                                      color: Color(0xFF16A34A),
                                      fontWeight: FontWeight.w600)),
                            ],
                          ),
                          const SizedBox(height: 10),
                          // List pekerjaan & aktivitas
                          ...works.map((w) => _PekerjaanItem(work: w)),
                        ] else ...[
                          Text(
                            'Data untuk kategori ${widget.katLabel.toLowerCase()} '
                            'akan ditarik secara otomatis dari sistem mitra.',
                            style: const TextStyle(
                                fontSize: 12, color: Color(0xFF64748B),
                                height: 1.4),
                          ),
                          const SizedBox(height: 6),
                          Row(
                            children: const [
                              SizedBox(
                                width: 12, height: 12,
                                child: CircularProgressIndicator(
                                    strokeWidth: 1.5,
                                    color: Color(0xFF94A3B8)),
                              ),
                              SizedBox(width: 6),
                              Text('Menunggu sinkronisasi...',
                                  style: TextStyle(
                                      fontSize: 12,
                                      color: Color(0xFF94A3B8))),
                            ],
                          ),
                        ],
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ],
        ],
      ),
    );
  }
}

// ─────────────────────────────────────────────────────────────
//  Pekerjaan item + aktivitas list
// ─────────────────────────────────────────────────────────────
class _PekerjaanItem extends StatelessWidget {
  final _Pekerjaan work;
  const _PekerjaanItem({required this.work});

  @override
  Widget build(BuildContext context) {
    final doneCount = work.aktivitas.where((a) => a.selesai).length;
    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: const Color(0xFFE2E8F0)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Expanded(
                child: Text(work.nama,
                    style: const TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w700,
                        color: Color(0xFF0F172A))),
              ),
              Text('$doneCount/${work.aktivitas.length} selesai',
                  style: const TextStyle(
                      fontSize: 10, color: Color(0xFF94A3B8))),
            ],
          ),
          if (work.aktivitas.isNotEmpty) ...[
            const SizedBox(height: 6),
            ...work.aktivitas.map((a) => Padding(
                  padding: const EdgeInsets.only(top: 4, left: 4),
                  child: Row(
                    children: [
                      Icon(
                        a.selesai
                            ? Icons.check_circle
                            : Icons.radio_button_unchecked,
                        size: 14,
                        color: a.selesai
                            ? const Color(0xFF16A34A)
                            : const Color(0xFF94A3B8),
                      ),
                      const SizedBox(width: 6),
                      Expanded(
                        child: Text(a.nama,
                            style: TextStyle(
                                fontSize: 11,
                                color: a.selesai
                                    ? const Color(0xFF374151)
                                    : const Color(0xFF6B7280),
                                decoration: a.selesai
                                    ? TextDecoration.lineThrough
                                    : null)),
                      ),
                      if (a.pelaksana.isNotEmpty)
                        Text(a.pelaksana,
                            style: const TextStyle(
                                fontSize: 10,
                                color: Color(0xFF94A3B8))),
                    ],
                  ),
                )),
          ],
        ],
      ),
    );
  }
}

// ─────────────────────────────────────────────────────────────
//  Reusable sub-widgets
// ─────────────────────────────────────────────────────────────
class _MetaChip extends StatelessWidget {
  final IconData icon;
  final String label;
  const _MetaChip({required this.icon, required this.label});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: const Color(0xFFF8FAFC),
        border: Border.all(color: const Color(0xFFE8EDF2)),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 11, color: const Color(0xFF475569)),
          const SizedBox(width: 4),
          Text(label,
              style: const TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w600,
                  color: Color(0xFF475569))),
        ],
      ),
    );
  }
}

class _StatCard extends StatelessWidget {
  final String label, value;
  const _StatCard({required this.label, required this.value});

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 10),
        decoration: BoxDecoration(
          gradient: const LinearGradient(
            colors: [Color(0xFFFEF2F2), Color(0xFFFFF5F5)],
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
          ),
          border: Border.all(color: const Color(0xFFFECACA)),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(label,
                style: const TextStyle(
                    fontSize: 8,
                    fontWeight: FontWeight.w800,
                    color: Color(0xFFB91C1C),
                    letterSpacing: 0.6)),
            const SizedBox(height: 4),
            Text(value,
                style: const TextStyle(
                    fontSize: 22,
                    fontWeight: FontWeight.w900,
                    color: Color(0xFF0F172A),
                    height: 1)),
          ],
        ),
      ),
    );
  }
}
