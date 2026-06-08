import 'dart:io';
import 'package:flutter/material.dart';
import 'api_service.dart';

/// ─────────────────────────────────────────────────────────────
///  Widget tombol "Cetak PDF Proyek Ini"
///  Bisa langsung di-paste ke dalam screen laporan tugas Flutter
/// ─────────────────────────────────────────────────────────────
class CetakPdfProyekButton extends StatefulWidget {
  final String projectId;
  final String projectName;
  final String token;

  const CetakPdfProyekButton({
    super.key,
    required this.projectId,
    required this.projectName,
    required this.token,
  });

  @override
  State<CetakPdfProyekButton> createState() => _CetakPdfProyekButtonState();
}

class _CetakPdfProyekButtonState extends State<CetakPdfProyekButton> {
  bool _loading = false;

  Future<void> _download() async {
    setState(() => _loading = true);

    try {
      final file = await TaskReportPdfService.downloadProjectPdf(
        projectId: widget.projectId,
        projectName: widget.projectName,
        token: widget.token,
      );

      if (!mounted) return;

      if (file != null) {
        _showSuccessSnackbar(file);
      }
    } catch (e) {
      if (!mounted) return;
      _showErrorSnackbar(e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _showSuccessSnackbar(File file) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        backgroundColor: const Color(0xFF166534),
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        content: Row(
          children: [
            const Icon(Icons.check_circle_outline, color: Colors.white, size: 18),
            const SizedBox(width: 8),
            const Expanded(
              child: Text(
                'PDF berhasil diunduh!',
                style: TextStyle(color: Colors.white, fontWeight: FontWeight.w600),
              ),
            ),
          ],
        ),
        action: SnackBarAction(
          label: 'Buka',
          textColor: Colors.white,
          onPressed: () => TaskReportPdfService.openPdf(file),
        ),
        duration: const Duration(seconds: 4),
      ),
    );
  }

  void _showErrorSnackbar(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        backgroundColor: const Color(0xFFB91C1C),
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        content: Row(
          children: [
            const Icon(Icons.error_outline, color: Colors.white, size: 18),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                'Gagal mengunduh PDF: $message',
                style: const TextStyle(color: Colors.white),
              ),
            ),
          ],
        ),
        duration: const Duration(seconds: 3),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: double.infinity,
      child: ElevatedButton.icon(
        onPressed: _loading ? null : _download,
        style: ElevatedButton.styleFrom(
          backgroundColor: const Color(0xFFB91C1C),
          foregroundColor: Colors.white,
          disabledBackgroundColor: const Color(0xFFB91C1C).withOpacity(0.6),
          padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 20),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          elevation: 3,
          shadowColor: const Color(0xFFB91C1C).withOpacity(0.4),
        ),
        icon: _loading
            ? const SizedBox(
                width: 16,
                height: 16,
                child: CircularProgressIndicator(
                  color: Colors.white,
                  strokeWidth: 2,
                ),
              )
            : const Icon(Icons.picture_as_pdf_outlined, size: 18),
        label: Text(
          _loading ? 'Mengunduh...' : 'Cetak PDF Proyek Ini',
          style: const TextStyle(
            fontWeight: FontWeight.w700,
            fontSize: 14,
            letterSpacing: 0.2,
          ),
        ),
      ),
    );
  }
}

/// ─────────────────────────────────────────────────────────────
///  Widget tombol "Cetak PDF Semua Proyek" (untuk halaman utama)
/// ─────────────────────────────────────────────────────────────
class CetakPdfSemuaButton extends StatefulWidget {
  final String token;

  const CetakPdfSemuaButton({super.key, required this.token});

  @override
  State<CetakPdfSemuaButton> createState() => _CetakPdfSemuaButtonState();
}

class _CetakPdfSemuaButtonState extends State<CetakPdfSemuaButton> {
  bool _loading = false;

  Future<void> _download() async {
    setState(() => _loading = true);
    try {
      final file = await TaskReportPdfService.downloadAllProjectsPdf(
        token: widget.token,
      );
      if (!mounted) return;
      if (file != null) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            backgroundColor: const Color(0xFF166534),
            behavior: SnackBarBehavior.floating,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            content: const Text(
              'PDF semua proyek berhasil diunduh!',
              style: TextStyle(color: Colors.white, fontWeight: FontWeight.w600),
            ),
            action: SnackBarAction(
              label: 'Buka',
              textColor: Colors.white,
              onPressed: () => TaskReportPdfService.openPdf(file),
            ),
          ),
        );
      }
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          backgroundColor: const Color(0xFFB91C1C),
          content: Text('Gagal: $e', style: const TextStyle(color: Colors.white)),
        ),
      );
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return OutlinedButton.icon(
      onPressed: _loading ? null : _download,
      style: OutlinedButton.styleFrom(
        foregroundColor: const Color(0xFFB91C1C),
        side: const BorderSide(color: Color(0xFFB91C1C), width: 1.5),
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 16),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      ),
      icon: _loading
          ? const SizedBox(
              width: 14, height: 14,
              child: CircularProgressIndicator(
                color: Color(0xFFB91C1C), strokeWidth: 2,
              ),
            )
          : const Icon(Icons.download_outlined, size: 16),
      label: Text(
        _loading ? 'Mengunduh...' : 'Cetak PDF',
        style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13),
      ),
    );
  }
}
