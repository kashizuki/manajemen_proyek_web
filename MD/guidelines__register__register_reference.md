# Register / Buat Akun Baru — Fungsi & Return Lengkap

---

## ALUR LENGKAP

```
User isi form (Nama, NIM, Email, Password)
        │
        ▼  [Web] handleRegister(e)
        │  [Flutter] _doRegister()
        │
        ▼
POST /api/auth/register/
Body: { nama, nim, email, password, password_confirm }
        │
        ▼  RegisterView.create()
        │
        ▼  RegisterSerializer.validate()  → cek password == password_confirm
        │
        ▼  RegisterSerializer.create()   → UserManager.create_user()
        │
        ▼  build_auth_response(user)
        │
        ▼
Response JSON:
{
  "success": true,
  "access": "<JWT token>",
  "refresh": "<JWT token>",
  "token": "<JWT token>",
  "user": { id, email, nim, nama, profile_picture_url, created_at }
}
```

---

## 1. MODEL — `User` & `UserManager`
### File: `api/models.py`

```python
class UserManager(BaseUserManager):

    def create_user(self, email, nim, nama, password=None):
        """
        Membuat user baru dan menyimpannya ke database.

        Parameters:
          email    (str) : email unik user
          nim      (str) : nomor induk mahasiswa unik
          nama     (str) : nama lengkap
          password (str) : plain-text, akan di-hash otomatis

        Return:
          User  — objek user yang sudah tersimpan di DB
        """
        email = self.normalize_email(email)
        user  = self.model(email=email, nim=nim, nama=nama)
        user.set_password(password)   # hash bcrypt
        user.save(using=self._db)
        return user                   # ← return: objek User


class User(AbstractBaseUser, PermissionsMixin):
    """
    Field wajib untuk register:
      email    — unique, EmailField
      nim      — unique, CharField max 20
      nama     — CharField max 255
      password — di-hash, tidak disimpan plain

    Field otomatis:
      id         — UUIDField (primary key, auto-generate)
      is_active  — BooleanField (default True)
      created_at — DateTimeField (auto_now_add)
    """
    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['nim', 'nama']
```

---

## 2. SERIALIZER — `RegisterSerializer`
### File: `api/serializers.py`

```python
class RegisterSerializer(serializers.ModelSerializer):
    """
    Input fields:
      email            (str, required) — harus unik
      nim              (str, required) — harus unik
      nama             (str, required)
      password         (str, required, min_length=6, write_only)
      password_confirm (str, required, write_only)
    """

    def validate(self, attrs):
        """
        Validasi lintas-field: password == password_confirm

        Return:
          dict attrs  — jika valid
        Raise:
          ValidationError("Password tidak cocok")  — jika tidak cocok
        """
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Password tidak cocok")
        return attrs   # ← return: dict attrs yang sudah divalidasi

    def create(self, validated_data):
        """
        Buat user baru di database.

        Steps:
          1. Hapus 'password_confirm' dari data (tidak disimpan)
          2. Panggil User.objects.create_user(**validated_data)

        Return:
          User  — objek user baru yang sudah tersimpan
        """
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user   # ← return: objek User baru
```

---

## 3. AUTHENTICATION HELPER
### File: `api/authentication.py`

```python
def build_auth_response(user, request):
    """
    Membangun response JSON yang dikembalikan setelah register/login berhasil.

    Parameters:
      user    — objek User yang baru dibuat
      request — HttpRequest (untuk build absolute URL foto profil)

    Return (dict):
      {
        'success': True,
        'access':  '<JWT token>',   # dipakai sebagai Bearer token
        'refresh': '<JWT token>',   # sama dengan access (stateless)
        'token':   '<JWT token>',   # alias untuk kompatibilitas
        'user': {
            'id':                  '<UUID>',
            'email':               'user@email.com',
            'nim':                 '123456789',
            'nama':                'John Doe',
            'profile_picture':     null,
            'profile_picture_url': null,
            'created_at':          '2026-06-08T10:00:00Z'
        }
      }
    """
    token = generate_jwt(user)
    return {
        'success': True,
        'access':  token,
        'refresh': token,
        'token':   token,
        'user':    UserSerializer(user, context={'request': request}).data,
    }


def generate_jwt(user):
    """
    Generate JWT token untuk user.

    Payload:
      user_id : str(user.id)
      email   : user.email
      exp     : sekarang + JWT_EXPIRATION_DAYS (dari settings)
      iat     : sekarang

    Return:
      str  — JWT token (signed dengan JWT_SECRET_KEY)
    """
    payload = {
        'user_id': str(user.id),
        'email':   user.email,
        'exp':     datetime.utcnow() + timedelta(days=settings.JWT_EXPIRATION_DAYS),
        'iat':     datetime.utcnow()
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    # ← return: str JWT token
```

---

## 4. VIEW — `RegisterView`
### File: `api/views.py`

```python
class RegisterView(generics.CreateAPIView):
    """
    Endpoint: POST /api/auth/register/
    Permission: AllowAny (tidak perlu token)
    """

    def create(self, request, *args, **kwargs):
        """
        Proses registrasi user baru.

        Request body (JSON):
          {
            "email":            "user@email.com",
            "nim":              "123456789",
            "nama":             "John Doe",
            "password":         "secret123",
            "password_confirm": "secret123"
          }

        Return — SUKSES (HTTP 201 Created):
          {
            "success": true,
            "access":  "<JWT>",
            "refresh": "<JWT>",
            "token":   "<JWT>",
            "user": {
              "id":                  "<UUID>",
              "email":               "user@email.com",
              "nim":                 "123456789",
              "nama":                "John Doe",
              "profile_picture":     null,
              "profile_picture_url": null,
              "created_at":          "2026-06-08T10:00:00Z"
            }
          }

        Return — GAGAL email duplikat (HTTP 400):
          { "success": false, "error": "Email sudah terdaftar." }

        Return — GAGAL NIM duplikat (HTTP 400):
          { "success": false, "error": "NIM sudah terdaftar." }

        Return — GAGAL validasi lain (HTTP 400):
          { "success": false, "error": "Pendaftaran gagal" }
        """
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            return Response(
                build_auth_response(user, request),
                status=status.HTTP_201_CREATED      # 201
            )

        errors  = serializer.errors
        message = 'Pendaftaran gagal'
        if 'email' in errors:
            message = 'Email sudah terdaftar.'
        elif 'nim' in errors:
            message = 'NIM sudah terdaftar.'

        return Response(
            {'success': False, 'error': message},
            status=status.HTTP_400_BAD_REQUEST      # 400
        )
```

---

## 5. URL
### File: `api/urls.py`

```python
path('api/auth/register/', RegisterView.as_view(), name='register'),

# Method : POST
# URL    : /api/auth/register/
# Auth   : tidak perlu (AllowAny)
```

---

## 6. WEB — Fungsi JavaScript
### File: `templates/components/login_modal.html`

```javascript
/* ── Buka modal & langsung pindah ke tab Register ── */
function openRegisterModal() {
    document.getElementById("login-modal").classList.remove("hidden");
    switchAuthTab("register");
    // Return: void
}

/* ── Pindah tab Login ↔ Register ── */
function switchAuthTab(tab) {
    // "login" atau "register"
    // Mengubah tampilan: form, tab aktif, teks footer
    // Return: void
}

/* ── Toggle tab dari footer link ── */
function toggleAuthFromFooter() {
    switchAuthTab(authTabActive === "login" ? "register" : "login");
    // Return: void
}

/* ── Simpan token & user ke localStorage ── */
function persistAuthSession(data) {
    // data = response JSON dari /api/auth/register/
    const token = data.access || data.token;
    localStorage.setItem("access_token", token);
    localStorage.setItem("refresh_token", data.refresh || token);
    localStorage.setItem("user", JSON.stringify(data.user));
    // Return: void
    // Throw: Error("Respons autentikasi tidak lengkap.") jika token/user null
}

/* ── Selesaikan proses auth (toast + redirect) ── */
function finishAuthSuccess(message) {
    showToast(message, "success");
    closeAuthModal();
    if (typeof updateHeaderUI === "function") updateHeaderUI();
    setTimeout(() => { window.location.href = "/proyek/"; }, 600);
    // Return: void
    // Side effect: redirect ke /proyek/ setelah 600ms
}

/* ── Handler submit form Register ── */
async function handleRegister(e) {
    e.preventDefault();

    // Input yang dibaca dari form:
    const nama     = document.getElementById("register-name").value.trim();
    const nim      = document.getElementById("register-nim").value.trim();
    const email    = document.getElementById("register-email").value.trim().toLowerCase();
    const password = document.getElementById("register-password").value;

    // HTTP Request:
    // POST /api/auth/register/
    // Body: { nama, nim, email, password }
    // Note: password_confirm TIDAK dikirim dari form (server tidak wajibkan dari web)

    // Return: void (async)
    // Side effect SUKSES:
    //   → persistAuthSession(data)   simpan token ke localStorage
    //   → finishAuthSuccess(...)     toast + redirect /proyek/
    // Side effect GAGAL:
    //   → showToast(error.message, "error")
}
```

---

## 7. RINGKASAN INPUT & OUTPUT

### Request

| Field | Tipe | Wajib | Validasi |
|-------|------|-------|----------|
| `email` | string | ✅ | format email, unik |
| `nim` | string | ✅ | max 20 karakter, unik |
| `nama` | string | ✅ | max 255 karakter |
| `password` | string | ✅ | min 6 karakter |
| `password_confirm` | string | ✅ (dari API) | harus == password |

### Response Sukses (201)

| Field | Tipe | Keterangan |
|-------|------|------------|
| `success` | bool | selalu `true` |
| `access` | string | JWT token untuk Authorization header |
| `refresh` | string | sama dengan access (stateless) |
| `token` | string | alias access |
| `user.id` | string (UUID) | |
| `user.email` | string | |
| `user.nim` | string | |
| `user.nama` | string | |
| `user.profile_picture` | string/null | path relatif |
| `user.profile_picture_url` | string/null | URL absolut |
| `user.created_at` | datetime | ISO 8601 |

### Response Gagal (400)

| Kondisi | Response |
|---------|----------|
| Email duplikat | `{ "success": false, "error": "Email sudah terdaftar." }` |
| NIM duplikat | `{ "success": false, "error": "NIM sudah terdaftar." }` |
| Password tidak cocok | `{ "success": false, "error": "Pendaftaran gagal" }` |
| Field wajib kosong | `{ "success": false, "error": "Pendaftaran gagal" }` |
