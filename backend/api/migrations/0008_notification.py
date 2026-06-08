# Generated migration for Notification model

from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0007_alter_tasksubmission_category'),
    ]

    operations = [
        migrations.CreateModel(
            name='Notification',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('recipient_name', models.CharField(help_text='Nama penerima notifikasi (biasanya PM)', max_length=255)),
                ('sender_name', models.CharField(help_text='Nama pengirim notifikasi', max_length=255)),
                ('tipe', models.CharField(choices=[('task_submitted', 'Tugas Disubmit'), ('task_approved', 'Tugas Disetujui'), ('task_rejected', 'Tugas Ditolak'), ('task_reviewed', 'Tugas Ditinjau')], default='task_submitted', max_length=50)),
                ('judul', models.CharField(max_length=255)),
                ('pesan', models.TextField()),
                ('sudah_dibaca', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('task_submission', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='notifications', to='api.tasksubmission')),
            ],
            options={
                'verbose_name': 'Notifikasi',
                'verbose_name_plural': 'Notifikasi',
                'db_table': 'notifications',
                'ordering': ['-created_at'],
            },
        ),
    ]
