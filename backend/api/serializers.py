from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Proyek, Pekerjaan, Aktivitas, BuktiAktivitas, TaskSubmission, Notification


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    profile_picture_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'nim', 'nama', 'profile_picture', 'profile_picture_url', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_profile_picture_url(self, obj):
        """Get the full URL for profile picture"""
        if obj.profile_picture:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_picture.url)
        return None


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'nim', 'nama', 'password', 'password_confirm']

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Password tidak cocok")
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(email=email, password=password)
            if not user:
                raise serializers.ValidationError('Email atau password salah')
            if not user.is_active:
                raise serializers.ValidationError('Akun tidak aktif')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Email dan password diperlukan')

        return attrs


class BuktiAktivitasSerializer(serializers.ModelSerializer):
    """Serializer untuk Bukti Aktivitas"""
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = BuktiAktivitas
        fields = ['id', 'file', 'file_url', 'ukuran_file', 'diunggah_pada']
        read_only_fields = ['id', 'diunggah_pada']

    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
        return None


class AktivitasSerializer(serializers.ModelSerializer):
    """Serializer untuk Aktivitas dengan Bukti nested"""
    bukti = BuktiAktivitasSerializer(many=True, read_only=True)

    class Meta:
        model = Aktivitas
        fields = ['id', 'nama', 'waktu_pelaksanaan', 'pelaksana', 'selesai', 
                 'evaluasi', 'rencana_tambahan', 'bukti', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class PekerjaanSerializer(serializers.ModelSerializer):
    """Serializer untuk Pekerjaan dengan Aktivitas nested"""
    aktivitas = AktivitasSerializer(many=True, read_only=True)

    class Meta:
        model = Pekerjaan
        fields = ['id', 'nama', 'kategori', 'deskripsi', 'lokasi', 
                 'tanggal_mulai', 'tanggal_selesai', 'pelaksana', 'pengawas',
                 'aktivitas', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class PekerjaanCreateSerializer(serializers.ModelSerializer):
    """Serializer untuk membuat Pekerjaan baru"""
    
    class Meta:
        model = Pekerjaan
        fields = ['nama', 'kategori', 'deskripsi', 'lokasi', 
                 'tanggal_mulai', 'tanggal_selesai', 'pelaksana', 'pengawas', 'id_proyek']
        extra_kwargs = {
            'id_proyek': {'write_only': True}
        }

    def create(self, validated_data):
        id_proyek = validated_data.pop('id_proyek')
        try:
            proyek = Proyek.objects.get(id=id_proyek)
        except Proyek.DoesNotExist:
            raise serializers.ValidationError({'id_proyek': 'Proyek tidak ditemukan'})
        
        validated_data['proyek'] = proyek
        return super().create(validated_data)


class ProyekSerializer(serializers.ModelSerializer):
    """Serializer untuk Proyek dengan Pekerjaan nested"""
    pekerjaan = PekerjaanSerializer(many=True, read_only=True)
    progress_persen = serializers.SerializerMethodField()
    progres = serializers.SerializerMethodField()  # alias untuk progress_persen

    class Meta:
        model = Proyek
        fields = ['id', 'nama', 'deskripsi', 'lokasi', 'tanggal_mulai', 
                 'tanggal_selesai', 'pelaksana', 'pengawas', 'status', 
                 'sudah_selesai', 'pekerjaan', 'progress_persen', 'progres',
                 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'progress_persen', 'progres']

    def get_progress_persen(self, obj):
        """Hitung progress berdasarkan aktivitas selesai"""
        try:
            total_activities = sum(p.aktivitas.count() for p in obj.pekerjaan.all())
            if total_activities == 0:
                return 0
            completed_activities = sum(p.aktivitas.filter(selesai=True).count() for p in obj.pekerjaan.all())
            return round((completed_activities / total_activities) * 100, 2)
        except Exception:
            return 0

    def get_progres(self, obj):
        """Alias untuk progress_persen"""
        return self.get_progress_persen(obj)


class ProyekCreateSerializer(serializers.ModelSerializer):
    """Serializer untuk membuat Proyek baru"""
    
    class Meta:
        model = Proyek
        fields = ['nama', 'deskripsi', 'lokasi', 'tanggal_mulai', 
                 'tanggal_selesai', 'pelaksana', 'pengawas']

    def create(self, validated_data):
        # Set user dari request context
        request = self.context.get('request')
        if request and request.user:
            validated_data['user'] = request.user
        return super().create(validated_data)


class TaskSubmissionSerializer(serializers.ModelSerializer):
    """Serializer untuk Task Submission"""
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = TaskSubmission
        fields = ['id', 'category', 'title', 'description', 'file', 'file_url',
                 'submitted_by', 'project_name', 'project_id', 'status', 
                 'deadline_date', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
        return None


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer untuk Notification"""
    
    class Meta:
        model = Notification
        fields = ['id', 'recipient_name', 'sender_name', 'task_submission', 
                 'tipe', 'judul', 'pesan', 'sudah_dibaca', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']