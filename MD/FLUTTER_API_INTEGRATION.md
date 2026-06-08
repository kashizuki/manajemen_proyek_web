# Flutter Integration Guide - ProManage API

## Base URL Configuration

Untuk menghubungkan Flutter app dengan Django backend, gunakan base URL berikut:

```dart
// lib/config/api_config.dart
class ApiConfig {
  // Ganti dengan IP laptop Anda atau gunakan emulator
  static const String baseUrl = 'http://10.24.80.141:8000';  // IP dari ALLOWED_HOSTS Django
  static const String apiBaseUrl = '$baseUrl/api';
  
  // Untuk Android Emulator
  // static const String baseUrl = 'http://10.0.2.2:8000';
  
  // Untuk iOS Simulator  
  // static const String baseUrl = 'http://localhost:8000';
}
```

---

## API Endpoints untuk Grafik & Timeline

### 1. **Dashboard Statistics** (Untuk Chart Analytics)

**Endpoint:** `GET /api/proyek/dashboard_stats/`

**Headers:**
```
Authorization: Bearer {token}
```

**Response:**
```json
{
  "summary": {
    "total_projects": 5,
    "total_works": 15,
    "total_activities": 45
  },
  "portfolio": {
    "status": {
      "Aktif": 3,
      "Selesai": 1,
      "Tertunda": 1
    },
    "works_per_project": {
      "Project A": 5,
      "Project B": 10
    }
  },
  "activities": {
    "percent": 67.5,
    "done": 30,
    "total": 45
  },
  "project_breakdown": [
    {
      "nama": "Project A",
      "status": "Aktif",
      "progres": 70,
      "total_activities": 10
    }
  ]
}
```

**Flutter Implementation:**
```dart
// lib/services/dashboard_service.dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../config/api_config.dart';

class DashboardService {
  Future<Map<String, dynamic>> getDashboardStats(String token) async {
    final response = await http.get(
      Uri.parse('${ApiConfig.apiBaseUrl}/proyek/dashboard_stats/'),
      headers: {
        'Authorization': 'Bearer $token',
        'Content-Type': 'application/json',
      },
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load dashboard stats');
    }
  }
}
```

**Widget Chart Example (using fl_chart):**
```dart
// lib/widgets/status_pie_chart.dart
import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

class StatusPieChart extends StatelessWidget {
  final Map<String, int> statusData;

  const StatusPieChart({required this.statusData});

  @override
  Widget build(BuildContext context) {
    return PieChart(
      PieChartData(
        sections: [
          PieChartSectionData(
            value: (statusData['Aktif'] ?? 0).toDouble(),
            title: 'Aktif',
            color: Colors.blue,
            radius: 50,
          ),
          PieChartSectionData(
            value: (statusData['Selesai'] ?? 0).toDouble(),
            title: 'Selesai',
            color: Colors.green,
            radius: 50,
          ),
          PieChartSectionData(
            value: (statusData['Tertunda'] ?? 0).toDouble(),
            title: 'Tertunda',
            color: Colors.orange,
            radius: 50,
          ),
        ],
      ),
    );
  }
}
```

---

### 2. **Project Timeline / Gantt Chart**

**Endpoint:** `GET /api/proyek/{project_id}/timeline/`

**Headers:**
```
Authorization: Bearer {token}
```

**Response:**
```json
{
  "project_id": "abc123",
  "project_name": "Sistem Informasi Perpustakaan",
  "timeline": [
    {
      "id": "work1",
      "nama": "Analisis Kebutuhan",
      "tanggal_mulai": "2024-01-01",
      "tanggal_selesai": "2024-01-15",
      "pelaksana": "Tim A",
      "lokasi": "Lab Komputer",
      "progres": 100
    },
    {
      "id": "work2",
      "nama": "Design Database",
      "tanggal_mulai": "2024-01-10",
      "tanggal_selesai": "2024-01-25",
      "pelaksana": "Tim B",
      "lokasi": "Ruang Meeting",
      "progres": 60
    }
  ]
}
```

**Flutter Implementation:**
```dart
// lib/services/timeline_service.dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../config/api_config.dart';

class TimelineService {
  Future<Map<String, dynamic>> getProjectTimeline(
    String token,
    String projectId,
  ) async {
    final response = await http.get(
      Uri.parse('${ApiConfig.apiBaseUrl}/proyek/$projectId/timeline/'),
      headers: {
        'Authorization': 'Bearer $token',
        'Content-Type': 'application/json',
      },
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load timeline');
    }
  }
}
```

**Model Class:**
```dart
// lib/models/timeline_item.dart
class TimelineItem {
  final String id;
  final String nama;
  final DateTime tanggalMulai;
  final DateTime tanggalSelesai;
  final String pelaksana;
  final String lokasi;
  final double progres;

  TimelineItem({
    required this.id,
    required this.nama,
    required this.tanggalMulai,
    required this.tanggalSelesai,
    required this.pelaksana,
    required this.lokasi,
    required this.progres,
  });

  factory TimelineItem.fromJson(Map<String, dynamic> json) {
    return TimelineItem(
      id: json['id'],
      nama: json['nama'],
      tanggalMulai: DateTime.parse(json['tanggal_mulai']),
      tanggalSelesai: DateTime.parse(json['tanggal_selesai']),
      pelaksana: json['pelaksana'],
      lokasi: json['lokasi'],
      progres: json['progres'].toDouble(),
    );
  }
}
```

**Gantt Chart Widget (using flutter_gantt_chart):**
```dart
// lib/widgets/gantt_chart_widget.dart
import 'package:flutter/material.dart';
import 'package:flutter_gantt_chart/flutter_gantt_chart.dart';
import '../models/timeline_item.dart';

class GanttChartWidget extends StatelessWidget {
  final List<TimelineItem> timelineData;

  const GanttChartWidget({required this.timelineData});

  @override
  Widget build(BuildContext context) {
    return GanttChart(
      data: timelineData.map((item) {
        return GanttChartItem(
          label: item.nama,
          startDate: item.tanggalMulai,
          endDate: item.tanggalSelesai,
          color: _getColorByProgress(item.progres),
        );
      }).toList(),
      showLegend: true,
      showDateLabels: true,
    );
  }

  Color _getColorByProgress(double progress) {
    if (progress >= 100) return Colors.green;
    if (progress >= 50) return Colors.orange;
    return Colors.red;
  }
}
```

**Alternative: Custom Gantt Chart dengan CustomPaint:**
```dart
// lib/widgets/custom_gantt_chart.dart
import 'package:flutter/material.dart';
import '../models/timeline_item.dart';

class CustomGanttChart extends StatelessWidget {
  final List<TimelineItem> items;

  const CustomGanttChart({required this.items});

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return Center(child: Text('Tidak ada data timeline'));
    }

    // Find date range
    final allDates = items.expand((item) => [
      item.tanggalMulai,
      item.tanggalSelesai,
    ]).toList();
    
    final minDate = allDates.reduce((a, b) => a.isBefore(b) ? a : b);
    final maxDate = allDates.reduce((a, b) => a.isAfter(b) ? a : b);
    final totalDays = maxDate.difference(minDate).inDays + 1;

    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Container(
        width: totalDays * 20.0 + 200,
        padding: EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Date header
            _buildDateHeader(minDate, maxDate, totalDays),
            SizedBox(height: 10),
            // Bars
            ...items.map((item) => _buildGanttBar(
              item,
              minDate,
              totalDays,
            )).toList(),
          ],
        ),
      ),
    );
  }

  Widget _buildDateHeader(DateTime minDate, DateTime maxDate, int totalDays) {
    return Row(
      children: [
        SizedBox(width: 150), // Space for labels
        ...List.generate(totalDays, (index) {
          final date = minDate.add(Duration(days: index));
          return Container(
            width: 20,
            alignment: Alignment.center,
            child: Text(
              '${date.day}',
              style: TextStyle(fontSize: 10),
            ),
          );
        }),
      ],
    );
  }

  Widget _buildGanttBar(TimelineItem item, DateTime minDate, int totalDays) {
    final startOffset = item.tanggalMulai.difference(minDate).inDays;
    final duration = item.tanggalSelesai.difference(item.tanggalMulai).inDays + 1;

    return Padding(
      padding: EdgeInsets.symmetric(vertical: 8),
      child: Row(
        children: [
          // Label
          Container(
            width: 150,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  item.nama,
                  style: TextStyle(fontWeight: FontWeight.bold, fontSize: 12),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                Text(
                  item.pelaksana,
                  style: TextStyle(fontSize: 10, color: Colors.grey),
                ),
              ],
            ),
          ),
          // Bar
          Stack(
            children: [
              // Background (full timeline)
              Container(
                width: totalDays * 20.0,
                height: 30,
                decoration: BoxDecoration(
                  color: Colors.grey[200],
                  borderRadius: BorderRadius.circular(4),
                ),
              ),
              // Actual bar
              Positioned(
                left: startOffset * 20.0,
                child: Container(
                  width: duration * 20.0,
                  height: 30,
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      colors: [Color(0xFFB91C1C), Color(0xFFEF4444)],
                    ),
                    borderRadius: BorderRadius.circular(4),
                  ),
                  alignment: Alignment.center,
                  child: Text(
                    '${item.progres.toInt()}%',
                    style: TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                      fontSize: 10,
                    ),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
```

---

### 3. **Full Project List (Untuk Dropdown / Selection)**

**Endpoint:** `GET /api/proyek/`

**Headers:**
```
Authorization: Bearer {token}
```

**Response:** Array of projects with full details including `pekerjaan` and nested `aktivitas`.

---

## Dependencies untuk Flutter

Tambahkan di `pubspec.yaml`:

```yaml
dependencies:
  flutter:
    sdk: flutter
  
  # HTTP & API
  http: ^1.1.0
  
  # State Management
  provider: ^6.1.1
  
  # Charts
  fl_chart: ^0.65.0
  syncfusion_flutter_charts: ^24.1.41  # Alternative untuk Gantt
  
  # Date utilities
  intl: ^0.18.1
  
  # Storage
  shared_preferences: ^2.2.2
```

---

## Complete Usage Example

```dart
// lib/screens/project_timeline_screen.dart
import 'package:flutter/material.dart';
import '../services/timeline_service.dart';
import '../widgets/custom_gantt_chart.dart';
import '../models/timeline_item.dart';

class ProjectTimelineScreen extends StatefulWidget {
  final String projectId;
  final String token;

  const ProjectTimelineScreen({
    required this.projectId,
    required this.token,
  });

  @override
  _ProjectTimelineScreenState createState() => _ProjectTimelineScreenState();
}

class _ProjectTimelineScreenState extends State<ProjectTimelineScreen> {
  final TimelineService _timelineService = TimelineService();
  List<TimelineItem> _timelineData = [];
  bool _isLoading = true;
  String _projectName = '';

  @override
  void initState() {
    super.initState();
    _loadTimeline();
  }

  Future<void> _loadTimeline() async {
    try {
      final data = await _timelineService.getProjectTimeline(
        widget.token,
        widget.projectId,
      );
      
      setState(() {
        _projectName = data['project_name'];
        _timelineData = (data['timeline'] as List)
            .map((item) => TimelineItem.fromJson(item))
            .toList();
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Gagal memuat timeline: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Timeline - $_projectName'),
        backgroundColor: Color(0xFFB91C1C),
      ),
      body: _isLoading
          ? Center(child: CircularProgressIndicator())
          : _timelineData.isEmpty
              ? Center(child: Text('Tidak ada data pekerjaan'))
              : SingleChildScrollView(
                  child: Padding(
                    padding: EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Gantt Chart - Jadwal Pekerjaan',
                          style: TextStyle(
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        SizedBox(height: 20),
                        CustomGanttChart(items: _timelineData),
                      ],
                    ),
                  ),
                ),
    );
  }
}
```

---

## Testing API dari Flutter

Gunakan tool seperti **Postman** atau **curl** untuk test endpoint sebelum integrasi:

```bash
# Login
curl -X POST http://10.24.80.141:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}'

# Get Timeline
curl -X GET http://10.24.80.141:8000/api/proyek/abc123/timeline/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"

# Get Dashboard Stats
curl -X GET http://10.24.80.141:8000/api/proyek/dashboard_stats/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## Troubleshooting

### 1. Connection Refused

Pastikan:
- Django server berjalan: `python manage.py runserver 0.0.0.0:8000`
- IP di `ALLOWED_HOSTS` sudah benar
- Firewall tidak memblokir port 8000

### 2. CORS Error

Backend sudah dikonfigurasi dengan `CORS_ALLOW_ALL_ORIGINS = True`, tapi pastikan `corsheaders` terinstall.

### 3. 401 Unauthorized

Token JWT mungkin expired (default 7 hari). Login ulang untuk mendapatkan token baru.

---

## Summary

✅ **Backend Django** sudah menyediakan:
- `/api/proyek/dashboard_stats/` → Data untuk chart analytics
- `/api/proyek/{id}/timeline/` → Data timeline/gantt untuk project tertentu
- Chart.js sudah dimuat di HTML frontend
- Gantt chart sudah terintegrasi di halaman project detail

✅ **Flutter Integration** siap dengan:
- Service classes untuk fetch data
- Model classes untuk parsing JSON
- Widget examples untuk Gantt Chart
- Complete screen example

Silakan copy kode di atas ke folder `flutter_application_1` Anda!
