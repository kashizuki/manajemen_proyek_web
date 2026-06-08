# Implementasi Sistem Notifikasi Implementasi → PM

## Ringkasan Fitur

Fitur notifikasi telah diimplementasikan untuk mendukung workflow berikut:

1. **Tim Implementasi** mengirimkan tugas ke "Laporan Tugas" (task submission)
2. Sistem secara **otomatis membuat notifikasi** untuk PM (Project Manager)
3. **PM menerima notifikasi** dan dapat melakukan review
4. Ketika PM **menyetujui atau menolak** tugas, **notifikasi dikirim balik** ke tim implementasi
5. Notifikasi dapat dilihat di aplikasi **Flutter** dan **Web**

## Backend - Django

### Model Baru: Notification

File: `backend/api/models.py`

```python
class Notification(models.Model):
    TIPE_PILIHAN = [
        ('task_submitted', 'Tugas Disubmit'),
        ('task_approved', 'Tugas Disetujui'),
        ('task_rejected', 'Tugas Ditolak'),
        ('task_reviewed', 'Tugas Ditinjau'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient_name = models.CharField(max_length=255)
    sender_name = models.CharField(max_length=255)
    task_submission = models.ForeignKey(TaskSubmission, on_delete=models.CASCADE, related_name='notifications')
    tipe = models.CharField(max_length=50, choices=TIPE_PILIHAN, default='task_submitted')
    judul = models.CharField(max_length=255)
    pesan = models.TextField()
    sudah_dibaca = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

### Endpoint Baru

#### 1. List Notifikasi
- **URL**: `GET /api/notifications/`
- **Auth**: Token JWT
- **Response**: List of notifications filtered by recipient_name (current user)

#### 2. Hitung Notifikasi Belum Dibaca
- **URL**: `GET /api/notifications/unread_count/`
- **Auth**: Token JWT
- **Response**: `{ "unread_count": 5 }`

#### 3. Tandai Sebagai Dibaca
- **URL**: `PATCH /api/notifications/{id}/mark_as_read/`
- **Auth**: Token JWT
- **Response**: Updated notification object

#### 4. Tandai Semua Sebagai Dibaca
- **URL**: `PATCH /api/notifications/mark_all_as_read/`
- **Auth**: Token JWT
- **Response**: `{ "message": "..." }`

#### 5. Notifikasi untuk PM
- **URL**: `GET /api/notifications/for_pm/`
- **Auth**: Token JWT (PM only)
- **Response**: List of all notifications for PM

### Integrasi dengan TaskSubmission

#### Saat Submit Tugas Implementasi
```python
# Trigger: TaskSubmissionViewSet.perform_create()
# Ketika category == 'implementation'
Notification.objects.create(
    recipient_name=pm_name,
    sender_name=task_submission.submitted_by,
    task_submission=task_submission,
    tipe='task_submitted',
    judul=f'Implementasi Baru: {task_submission.title}',
    pesan=f'Tim implementasi telah mengirimkan tugas...'
)
```

#### Saat Update Status
```python
# Trigger: TaskSubmissionViewSet.update_status()
# Untuk status: approved, rejected, reviewed
Notification.objects.create(
    recipient_name=submission.submitted_by,
    sender_name=pm_name,
    task_submission=submission,
    tipe='task_approved|task_rejected|task_reviewed',
    judul=f'Implementasi {status}: {submission.title}',
    pesan=f'Implementasi Anda telah {status} oleh {pm_name}...'
)
```

## Flutter - Client Side

### File Baru

#### 1. Model: `lib/models/notification_model.dart`
- Definisi class `Notification` dengan parsing JSON
- Helper methods: `getTypeDisplay()`, `getTypeColor()`

#### 2. Service: `lib/services/notification_service.dart`
- `getNotifications()`: Get all notifications
- `getUnreadCount()`: Get unread count
- `markAsRead(id)`: Mark single notification as read
- `markAllAsRead()`: Mark all as read
- `getPMNotifications()`: Get PM notifications (PM only)

#### 3. View: `lib/view/notification_page.dart`
- Notification list dengan pull-to-refresh
- Notification detail modal
- Mark as read functionality
- Icon dan color berdasarkan notification type

### Integrasi ke Aplikasi

#### 1. Tambah ke Main Navigation
Edit `lib/main.dart` atau file navigation utama:

```dart
// Import
import 'view/notification_page.dart';

// Di navigation menu, tambahkan:
ListTile(
  leading: Icon(Icons.notifications_rounded),
  title: Text('Notifikasi'),
  onTap: () {
    Navigator.of(context).push(
      MaterialPageRoute(builder: (_) => const NotificationPage()),
    );
  },
),
```

#### 2. Tambah Badge Unread Count
Di app bar atau menu icon:

```dart
StreamBuilder<int>(
  stream: _notificationStream,  // Refresh periodically
  builder: (context, snapshot) {
    int unreadCount = snapshot.data ?? 0;
    return Stack(
      children: [
        IconButton(
          icon: Icon(Icons.notifications_rounded),
          onPressed: () {
            Navigator.of(context).push(
              MaterialPageRoute(builder: (_) => const NotificationPage()),
            );
          },
        ),
        if (unreadCount > 0)
          Positioned(
            right: 8,
            top: 8,
            child: Container(
              padding: EdgeInsets.all(2),
              decoration: BoxDecoration(
                color: Colors.red,
                borderRadius: BorderRadius.circular(6),
              ),
              constraints: BoxConstraints(minWidth: 16, minHeight: 16),
              child: Text(
                unreadCount.toString(),
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 10,
                  fontWeight: FontWeight.bold,
                ),
                textAlign: TextAlign.center,
              ),
            ),
          ),
      ],
    );
  },
)
```

#### 3. Update Task Report Page
Di `lib/view/task_report_page.dart`, tambahkan notifikasi auto-create:

```dart
// Setelah submit task implementation, trigger notification
void _submitImplementationTask() async {
  // ... existing code ...
  
  // Notify PM
  try {
    await taskSubmissionService.createTaskSubmission(taskData);
    // Notifikasi akan auto-created di backend
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text('Tugas disubmit dan PM telah diberitahu'),
        backgroundColor: Colors.green,
      ),
    );
    // Refresh notification count
    _refreshNotificationCount();
  } catch (e) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Error: $e')),
    );
  }
}
```

## Workflow Lengkap

### 1. Implementation Team Submit Task
```
[Implementation Team]
     ↓
[Submit Implementasi ke "Laporan Tugas"]
     ↓
[Backend: TaskSubmissionViewSet.perform_create()]
     ↓
[Create Notification dengan tipe='task_submitted']
     ↓
[Notification dikirim ke PM]
```

### 2. PM Review & Action
```
[PM melihat Notifikasi]
     ↓
[PM buka Detail Tugas di Task Report]
     ↓
[PM klik "Approve" atau "Reject"]
     ↓
[Backend: TaskSubmissionViewSet.update_status()]
     ↓
[Create Notification dengan tipe='task_approved/rejected']
     ↓
[Notification dikirim ke Implementation Team]
```

### 3. Implementation Team Get Feedback
```
[Implementation Team melihat Notifikasi]
     ↓
[Feedback dari PM diterima]
     ↓
[Jika ditolak, bisa revisi dan submit lagi]
```

## Database Migration

Migration files telah dibuat:
- `0008_notification.py` - Create Notification model

Untuk apply:
```bash
cd backend
python manage.py migrate api
```

## API Usage Examples

### JavaScript/Flutter
```dart
// Get notifications
final notificationService = NotificationService();
final notifications = await notificationService.getNotifications();

// Get unread count
final unreadCount = await notificationService.getUnreadCount();

// Mark as read
await notificationService.markAsRead(notificationId);

// Mark all as read
await notificationService.markAllAsRead();

// Get PM notifications
final pmNotifications = await notificationService.getPMNotifications();
```

### cURL
```bash
# Get notifications
curl -X GET "http://localhost:8000/api/notifications/" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get unread count
curl -X GET "http://localhost:8000/api/notifications/unread_count/" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Mark as read
curl -X PATCH "http://localhost:8000/api/notifications/{id}/mark_as_read/" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Mark all as read
curl -X PATCH "http://localhost:8000/api/notifications/mark_all_as_read/" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Testing

### 1. Test Backend API
```bash
# Start Django server
cd backend
python manage.py runserver

# Create test notification via Django shell
python manage.py shell
from api.models import Notification, TaskSubmission
from django.utils import timezone

# Get a task submission
task = TaskSubmission.objects.first()

# Create a notification
Notification.objects.create(
    recipient_name="PM User",
    sender_name="Implementation User",
    task_submission=task,
    tipe="task_submitted",
    judul="Test Notifikasi",
    pesan="Ini adalah test notifikasi"
)
```

### 2. Test Flutter App
1. Jalankan Flutter app
2. Login dengan credentials
3. Navigate ke Notification Page
4. Verify notifications ditampilkan
5. Klik untuk mark as read
6. Verify unread count updated

## Status

✅ **COMPLETED**
- Notification Model dibuat
- Migration dibuat dan siap
- API Endpoints diimplementasi
- TaskSubmission integration selesai
- Flutter UI dibuat
- Service layer dibuat

## Notes

- Sistem menggunakan `recipient_name` dan `sender_name` (string) bukan ForeignKey untuk fleksibilitas
- Notifications di-filter berdasarkan current user's nama
- PM adalah user dengan `is_staff=True`
- Notifikasi otomatis dibuat, tidak perlu manual trigger
