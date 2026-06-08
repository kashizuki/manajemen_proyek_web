# Login dengan JWT — Fungsi & Return Lengkap

---

## ALUR LENGKAP

```
User isi form (Email + Password)
        │
        ▼  [Web] handleLogin(e)
        │
        ▼
POST /api/auth/login/
Body: { "email": "...", "password": "..." }
        │
        ▼  LoginView.post()
        │
        ├─ LoginSerializer.validate()       → cek email & password tidak kosong
        │
        ├─ User.objects.get(email=email)    → cari user di DB
        │
        ├─ verify_user_password(user, pwd)  → verifikasi hash bcrypt
        │
        ▼  build_auth_response(user)
        │
        ▼
Response JSON (200):
{
  "success": true,
  "access":  "<JWT>",
  "refresh": "<JWT>",
  "token":   "<JWT>",
  "user": { id, email, nim, nama, profile_picture_url, created_at }
}
        │
        ▼  [Web] persistAuthSession(data)
        │    → localStorage.setItem("access_token", token)
        │    → localStorage.setItem("refresh_token", token)
        │    → localStorage.setItem("user", JSON.stringify(user))
        │
        ▼  finishAuthSuccess("Login berhasil!")
             → toast sukses
             → redirect ke /proyek/
```

---

## 1. MODEL — `User` & Password Verification
### File: `api/models.py`

```python
class User(AbstractBaseUser, PermissionsMixin):
    """
    Field yang dicek saat login:
      email    — dipakai sebagai USERNAME_FIELD (case-insensitive lookup)
      password — disimpan dalam format hash bcrypt
      is_active — harus True agar bisa login
    """
    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['nim', 'nama']
```

---

## 2. AUTHENTICATION HELPERS
### File: `api/authentication.py`

```python
def verify_user_password(user, password):
    """
    Verifikasi password user, dengan fallback untuk
    password lama yang tersimpan sebagai plain-text.

    Parameters:
      user     — objek User dari DB
      password — plain-text password dari form

    Steps:
      1. user.check_password(password) → cek bcrypt hash (normal)
      2. Jika gagal & password lama plain-text == input → rehash otomatis
         user.set_password(password)
         user.save(update_fields=['password'])

    Return:
      True   — password benar
      False  — password salah
    """


def build_auth_response(user, request):
    """
    Membangun response JSON standar setelah login/register berhasil.

    Parameters:
      user    — objek User yang berhasil login
      request — HttpRequest (untuk build absolute URL foto profil)

    Return (dict):
      {
        'success': True,
        'access':  '<JWT token>',
        'refresh': '<JWT token>',   # sama dengan access (stateless JWT)
        'token':   '<JWT token>',   # alias untuk kompatibilitas
        'user': {
          'id':                  '<UUID>',
          'email':               'user@email.com',
          'nim':                 '123456789',
          'nama':                'John Doe',
          'profile_picture':     null | '/media/...',
          'profile_picture_url': null | 'http://...',
          'created_at':          '2026-06-08T10:00:00Z'
        }
      }
    """


def generate_jwt(user):
    """
    Membuat JWT token baru untuk user.

    Payload yang diembed ke dalam token:
      user_id : str(user.id)    → UUID user
      email   : user.email
      exp     : now + JWT_EXPIRATION_DAYS  (dari settings.py)
      iat     : now              → waktu token dibuat

    Signing:
      algorithm : settings.JWT_ALGORITHM   (contoh: 'HS256')
      key       : settings.JWT_SECRET_KEY

    Return:
      str  — JWT token
             contoh: "eyJhbGciOiJIUzI1NiIsInR5cCI6..."
    """


def decode_jwt(token):
    """
    Mendekode dan memverifikasi JWT token.

    Return:
      dict payload — jika token valid
        {
          'user_id': '<UUID>',
          'email':   'user@email.com',
          'exp':     1234567890,
          'iat':     1234567890
        }

    Raise (semua berupa AuthenticationFailed dari DRF):
      ExpiredSignatureError  → 'Token telah kadaluarsa'
      InvalidTokenError      → 'Token tidak valid'
      Exception lain         → 'Gagal memproses token'
    """


class JWTAuthentication(BaseAuthentication):
    """
    Custom authentication backend — dipakai DRF untuk semua
    endpoint yang butuh IsAuthenticated.

    Cara kerja: baca header Authorization setiap request.

    def authenticate(self, request):
        '''
        Baca Authorization header → decode JWT → cari User.

        Return:
          (User, token)  — tuple jika token valid & user aktif
          None           — jika tidak ada header Authorization
                           (biarkan DRF lanjut ke backend lain)

        Raise AuthenticationFailed jika:
          - Format header salah (bukan "Bearer <token>")
          - Token expired / invalid
          - user_id tidak ada di payload
          - User tidak ditemukan di DB
          - User is_active == False
        '''

    def authenticate_header(self, request):
        return 'Bearer'   # ← return: string yang dikirim di WWW-Authenticate
    """
```

---

## 3. SERIALIZER — `LoginSerializer`
### File: `api/serializers.py`

```python
class LoginSerializer(serializers.Serializer):
    """
    Input fields:
      email    (str, required) — EmailField
      password (str, required) — write_only
    """

    def validate(self, attrs):
        """
        Validasi bahwa email & password tidak kosong.
        (Autentikasi sebenarnya dilakukan di View, bukan di sini)

        Return:
          dict attrs  — { 'email': '...', 'password': '...' }
                        jika keduanya tidak kosong

        Raise ValidationError:
          'Email dan password diperlukan'  — jika salah satu kosong
        """
```

---

## 4. VIEW — `LoginView`
### File: `api/views.py`

```python
class LoginView(generics.GenericAPIView):
    """
    Endpoint: POST /api/auth/login/
    Permission: AllowAny (tidak perlu token)
    """

    def post(self, request):
        """
        Proses login user.

        Request body (JSON):
          {
            "email":    "user@email.com",
            "password": "secret123"
          }

        ── Langkah internal ──
          1. LoginSerializer.validate()      → cek tidak kosong
          2. User.objects.get(email=email)   → lookup case-insensitive
          3. user.is_active                  → cek akun aktif
          4. verify_user_password(user, pwd) → verifikasi hash
          5. build_auth_response(user)       → buat token + response

        ── Return SUKSES (HTTP 200) ──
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

        ── Return GAGAL: field kosong / invalid (HTTP 400) ──
          { "success": false, "error": "Email dan password diperlukan" }
          { "success": false, "error": "<pesan error pertama dari serializer>" }

        ── Return GAGAL: email tidak ditemukan (HTTP 401) ──
          { "success": false, "error": "Email atau kata sandi tidak sesuai." }

        ── Return GAGAL: akun tidak aktif (HTTP 403) ──
          { "success": false, "error": "Akun tidak aktif. Hubungi administrator." }

        ── Return GAGAL: password salah (HTTP 401) ──
          { "success": false, "error": "Email atau kata sandi tidak sesuai." }
        """
```

---

## 5. URL
### File: `api/urls.py`

```python
path('api/auth/login/', LoginView.as_view(), name='login'),

# Method : POST
# URL    : /api/auth/login/
# Auth   : tidak perlu (AllowAny)
```

---

## 6. WEB — Fungsi JavaScript
### File: `templates/components/login_modal.html` & `templates/base.html`

```javascript
/* ═══════════════════════════════════════════════
   LOGIN_MODAL.HTML
   ═══════════════════════════════════════════════ */

async function parseAuthResponse(response) {
    /**
     * Parse JSON response dari fetch, lempar error jika tidak OK.
     *
     * Parameters: response — fetch Response object
     *
     * Return:
     *   data (object)  — parsed JSON jika response.ok == true
     *
     * Throw:
     *   Error(data.error | data.detail | "Permintaan gagal.")
     *   — jika response.ok == false
     */
}

function persistAuthSession(data) {
    /**
     * Simpan token dan data user ke localStorage setelah login berhasil.
     *
     * Parameters:
     *   data — object respons dari /api/auth/login/ atau /api/auth/register/
     *          { access, refresh, token, user }
     *
     * Side effects:
     *   localStorage.setItem("access_token",  token)
     *   localStorage.setItem("refresh_token", data.refresh || token)
     *   localStorage.setItem("user",          JSON.stringify(data.user))
     *
     * Return: void
     *
     * Throw:
     *   Error("Respons autentikasi tidak lengkap.")
     *   — jika token atau data.user null/undefined
     */
}

function finishAuthSuccess(message) {
    /**
     * Tampilkan toast sukses dan redirect ke halaman proyek.
     *
     * Parameters:
     *   message (str) — teks yang ditampilkan di toast
     *
     * Side effects:
     *   showToast(message, "success")
     *   closeAuthModal()
     *   updateHeaderUI()            — update avatar & nama di header
     *   window.location.href = "/proyek/"  (delay 600ms)
     *
     * Return: void
     */
}

async function handleLogin(e) {
    /**
     * Handler submit form Login.
     *
     * Input dari form DOM:
     *   #login-email    → email (di-trim + toLowerCase)
     *   #login-password → password
     *
     * Steps:
     *   1. e.preventDefault()           — cegah reload halaman
     *   2. Disable tombol submit
     *   3. fetch POST /api/auth/login/  — kirim { email, password }
     *   4. parseAuthResponse()          — parse & cek error
     *   5. persistAuthSession()         — simpan token ke localStorage
     *   6. finishAuthSuccess()          — toast + redirect
     *
     * Return: void (async)
     *
     * Error (catch):
     *   showToast(error.message || "Login gagal", "error")
     *
     * Finally:
     *   Re-enable tombol submit
     */
}


/* ═══════════════════════════════════════════════
   BASE.HTML — Fungsi JWT & Session
   ═══════════════════════════════════════════════ */

function getToken() {
    /**
     * Ambil JWT access token dari localStorage.
     *
     * Return:
     *   string | null  — token jika ada, null jika belum login
     */
    return localStorage.getItem("access_token");
}

function isAuthenticated() {
    /**
     * Cek apakah user sedang login DAN token belum expired.
     *
     * Steps:
     *   1. getToken()              → ambil token
     *   2. Decode payload base64   → JSON.parse(atob(token.split('.')[1]))
     *   3. Cek payload.exp vs Date.now()/1000
     *   4. Jika expired → hapus semua localStorage, return false
     *
     * Return:
     *   true   — token ada dan belum expired
     *   false  — tidak ada token, atau token sudah expired, atau token invalid
     *
     * Side effect jika expired/invalid:
     *   localStorage.removeItem("access_token")
     *   localStorage.removeItem("refresh_token")
     *   localStorage.removeItem("user")
     */
}

function getCurrentUser() {
    /**
     * Ambil data user yang tersimpan di localStorage.
     *
     * Return:
     *   object  — { id, email, nim, nama, profile_picture_url, ... }
     *             jika user sudah login
     *   null    — jika belum login atau data rusak/kosong
     */
    return JSON.parse(localStorage.getItem('user') || 'null');
}

async function apiRequest(url, options = {}) {
    /**
     * Wrapper fetch yang otomatis menyisipkan JWT Bearer token
     * ke setiap request API.
     *
     * Parameters:
     *   url     (str)    — path API, contoh: '/proyek/'
     *                      akan menjadi fetch('/api/proyek/')
     *   options (object) — opsi fetch standar (method, body, headers, dll.)
     *
     * Behavior:
     *   - Sisipkan header: Authorization: Bearer <token>
     *   - Sisipkan header: Content-Type: application/json
     *   - Response 401 → _handleUnauthenticated() → redirect login
     *   - Response 204 → return true (DELETE sukses tanpa body)
     *   - Response JSON → parse & return data
     *   - Response binary (PDF/Excel) → return Response mentah
     *   - Response not OK → throw Error(data.error | data.detail | ...)
     *
     * Return:
     *   array   — jika DRF mengembalikan list langsung
     *   array   — jika DRF mengembalikan { results: [...], count: N }
     *   object  — jika response berupa single object
     *   true    — jika HTTP 204 (No Content)
     *   Response— jika content-type bukan JSON (binary file)
     *   null    — jika HTTP 401 (token expired/invalid)
     *
     * Throw:
     *   Error(message) — untuk semua error non-401
     */
}

function _handleUnauthenticated() {
    /**
     * Dipanggil oleh apiRequest() saat menerima HTTP 401.
     * Bersihkan session dan redirect ke login.
     *
     * Side effects:
     *   localStorage.removeItem("access_token")
     *   localStorage.removeItem("refresh_token")
     *   localStorage.removeItem("user")
     *   updateHeaderUI()   — reset tampilan header
     *
     * Logic redirect:
     *   Jika pathname == "/" → openLoginModal() (tidak redirect)
     *   Selainnya            → window.location.href = "/?login=1"
     *
     * Return: void
     * Guard: flag _redirectingToLogin mencegah multiple redirect serentak
     */
}

function openLoginModal() {
    /**
     * Tampilkan modal auth dan set ke tab Login.
     *
     * Side effects:
     *   #login-modal classList.remove("hidden")
     *   switchAuthTab("login")
     *   lucide.createIcons()
     *
     * Return: void
     */
}

function closeAuthModal() {
    /**
     * Sembunyikan modal auth.
     *
     * Side effects:
     *   #login-modal classList.add("hidden")
     *
     * Return: void
     */
}
```

---

## 7. RINGKASAN INPUT & OUTPUT

### Request Login

| Field | Tipe | Wajib | Keterangan |
|-------|------|-------|-----------|
| `email` | string | ✅ | case-insensitive lookup |
| `password` | string | ✅ | plain-text, min 6 karakter |

### Response Sukses (200)

| Field | Tipe | Keterangan |
|-------|------|-----------|
| `success` | bool | selalu `true` |
| `access` | string | JWT — dipakai sebagai `Authorization: Bearer <token>` |
| `refresh` | string | sama dengan access (stateless) |
| `token` | string | alias access |
| `user.id` | string (UUID) | |
| `user.email` | string | |
| `user.nim` | string | |
| `user.nama` | string | |
| `user.profile_picture_url` | string/null | URL absolut foto profil |
| `user.created_at` | datetime | ISO 8601 |

### Response Gagal

| HTTP | Kondisi | `error` |
|------|---------|---------|
| 400 | Field kosong / format salah | `"Email dan password diperlukan"` |
| 401 | Email tidak terdaftar | `"Email atau kata sandi tidak sesuai."` |
| 401 | Password salah | `"Email atau kata sandi tidak sesuai."` |
| 403 | Akun tidak aktif | `"Akun tidak aktif. Hubungi administrator."` |

---

## 8. CARA JWT DIPAKAI SETELAH LOGIN

```
Login berhasil
    ↓
localStorage["access_token"] = "<JWT>"
localStorage["user"] = '{"id":...,"email":...}'
    ↓
Setiap request API berikutnya:
    apiRequest('/proyek/')
        ↓
    fetch('/api/proyek/', {
        headers: { "Authorization": "Bearer <JWT>" }
    })
        ↓
    Server: JWTAuthentication.authenticate()
        → decode_jwt(token)         — verifikasi signature & exp
        → User.objects.get(id=...)  — cari user
        → return (user, token)      — inject ke request.user
        ↓
    View berjalan dengan request.user = objek User
```

---

## 9. STRUKTUR JWT TOKEN

```
Header . Payload . Signature
  (base64)  (base64)  (HMAC-SHA256)

Payload (decoded):
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "email":   "user@email.com",
  "exp":     1749999999,   ← Unix timestamp expired
  "iat":     1749913599    ← Unix timestamp dibuat
}
```

> `isAuthenticated()` di browser mendecode bagian Payload
> (`atob(token.split('.')[1])`) untuk cek `exp` secara lokal
> **tanpa perlu request ke server**.
