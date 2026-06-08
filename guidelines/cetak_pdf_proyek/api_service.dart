import 'dart:io';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';
import 'package:open_filex/open_filex.dart';
import 'package:intl/intl.dart';

/// Ganti dengan base URL server kamu
const String kBaseUrl = 'http://127.0.0.1:8000';

/// Service untuk download PDF Laporan Tugas
class TaskReportPdfService {
  /// Download PDF satu proyek (Cetak PDF Proyek Ini)
  /// [projectId] : ID proyek
  /// [projectName] : nama proyek (untuk nama file)
  /// [token] : JWT access_token dari localStorage / SharedPreferences
  static Future<File?> downloadProjectPdf({
    required String projectId,
    required String projectName,
    required String token,
  }) async {
    final url = Uri.parse(
      '$kBaseUrl/api/reports/task-report/$projectId/pdf/',
    );

    final response = await http.get(
      url,
      headers: {
        'Authorization': 'Bearer $token',
        'Accept': 'application/pdf',
      },
    );

    if (response.statusCode == 200) {
      // Simpan ke folder Downloads / temp
      final dir = await getApplicationDocumentsDirectory();
      final safeName = projectName
          .replaceAll(RegExp(r'[^a-zA-Z0-9]'), '_')
          .substring(0, projectName.length.clamp(0, 20));
      final dateStr = DateFormat('yyyy-MM-dd').format(DateTime.now());
      final filePath = '${dir.path}/LaporanTugas_${safeName}_$dateStr.pdf';

      final file = File(filePath);
      await file.writeAsBytes(response.bodyBytes);
      return file;
    } else {
      throw Exception('Gagal mengunduh PDF (${response.statusCode})');
    }
  }

  /// Download PDF semua proyek (Cetak PDF Semua)
  static Future<File?> downloadAllProjectsPdf({
    required String token,
  }) async {
    final url = Uri.parse('$kBaseUrl/api/reports/task-report/pdf/');

    final response = await http.get(
      url,
      headers: {
        'Authorization': 'Bearer $token',
        'Accept': 'application/pdf',
      },
    );

    if (response.statusCode == 200) {
      final dir = await getApplicationDocumentsDirectory();
      final dateStr = DateFormat('yyyy-MM-dd').format(DateTime.now());
      final filePath = '${dir.path}/LaporanTugas_$dateStr.pdf';

      final file = File(filePath);
      await file.writeAsBytes(response.bodyBytes);
      return file;
    } else {
      throw Exception('Gagal mengunduh PDF semua proyek (${response.statusCode})');
    }
  }

  /// Buka file PDF yang sudah diunduh
  static Future<void> openPdf(File file) async {
    await OpenFilex.open(file.path);
  }
}
