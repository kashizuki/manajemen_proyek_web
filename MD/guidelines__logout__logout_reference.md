# Logout — Fungsi & Return Lengkap

---

## ALUR LENGKAP

```
User klik tombol "Logout" di dropdown header
        │
        ▼  [Web] logout()
        │
        ▼
POST /api/auth/logout/
Header: Authorization: Bearer <token>   (opsional)
        │
        ▼  LogoutView.post()
        │
        ▼
Response JSON (200):
{ "success": true, "message": "Logout berhasil." }
        │
        ▼  (kembali ke logout() di browser, terlepas sukses/gagal)
        │
        ▼
localStorage.removeItem("access_token")
localStorage.removeItem("refresh_token")
localStorage.removeItem("user")
        │
        ▼
window.location.href = "/"   → redirect ke Home
```

> **Catatan:** JWT bersifat stateless — server tidak menyimpan sesi.
> Logout cukup dengan menghapus token di sisi client.
> Request ke server hanya bersifat notifikasi (fire-and-forget),
> bukan keharusan. Meskipun fetch gagal, logout tetap terjadi.

---

## 1. VIEW — `LogoutView`
### File: `api/views.py`

```python
class LogoutView(generics.GenericAPIView):
    """
    Endpoint: POST /api/auth/logout/
    Permission: AllowAny (tidak wajib token — JWT stateless)
    Authentication: tidak diproses (authentication_classes = [])

    Karena JWT stateless, server tidak menyimpan dan tidak
    perlu invalidasi token. View ini hanya mengembalikan respons
    sukses sebagai konfirmasi kepada client.
    """

    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """
        Terima POST request logout.

        Request body : tidak ada (boleh kosong)
        Request header: Authorization: Bearer <token>  (opsional)

        Return (HTTP 200):
          {
            "success": true,
            "message": "Logout berhasil."
          }

        Tidak ada Return gagal — selalu 200 OK.
        """
        return Response({
            'success': True,
            'message': 'Logout berhasil.'
        })
        # HTTP status default: 200 OK
```

---

## 2. URL
### File: `api/urls.py`

```python
path('api/auth/logout/', LogoutView.as_view(), name='logout'),

# Method : POST
# URL    : /api/auth/logout/
# Auth   : AllowAny (tidak perlu token)
# Body   : tidak ada
```

---

## 3. WEB — Fungsi JavaScript
### File: `templates/components/header.html`

```javascript
async function logout() {
    /**
     * Proses logout: kirim notifikasi ke server, lalu bersihkan
     * session di client dan redirect ke Home.
     *
     * Steps:
     *   1. Ambil token dari localStorage
     *   2. fetch POST /api/auth/logout/  (fire-and-forget)
     *      - Jika berhasil  : lanjut ke step 3
     *      - Jika gagal/error: tetap lanjut ke step 3 (catch diabaikan)
     *   3. localStorage.removeItem("access_token")
     *   4. localStorage.removeItem("refresh_token")
     *   5. localStorage.removeItem("user")
     *   6. window.location.href = "/"   → redirect ke Home
     *
     * Return: void (async)
     *
     * Side effects:
     *   - Menghapus semua data session dari localStorage
     *   - Redirect ke "/"
     *   - Error fetch hanya di-log ke console, tidak dilempar ke UI
     */
    const token = localStorage.getItem('access_token');
    try {
        await fetch('/api/auth/logout/', {
            method: 'POST',
            headers: token ? { 'Authorization': `Bearer ${token}` } : {},
        });
    } catch (error) {
        console.error('Logout error:', error);  // tidak menghentikan logout
    }
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    window.location.href = '/';
}


function updateHeaderUI() {
    /**
     * Update tampilan header sesuai status login.
     * Dipanggil setelah login, logout, atau perubahan localStorage.
     *
     * Logic:
     *   - Jika token & user ada di localStorage:
     *       → Sembunyikan #auth-buttons (Login/Register)
     *       → Tampilkan #user-display (avatar + nama + dropdown)
     *       → Isi nama, email, foto profil dari object user
     *   - Jika token/user tidak ada:
     *       → Tampilkan #auth-buttons
     *       → Sembunyikan #user-display
     *
     * Return: void
     *
     * Side effects:
     *   - Mengubah class CSS elemen header (hidden/flex)
     *   - Mengubah textContent #user-name dan #user-email
     *   - Mengubah src #header-avatar-img jika ada foto profil
     *   - Memanggil lucide.createIcons() untuk render ikon
     */
}


function toggleUserMenu() {
    /**
     * Toggle visibilitas dropdown menu user di header
     * (berisi link Profil, Proyek, dan tombol Logout).
     *
     * Return: void
     *
     * Side effect:
     *   #user-menu classList.toggle("hidden")
     */
    document.getElementById('user-menu').classList.toggle('hidden');
}


// Event: tutup dropdown jika klik di luar area tombol user
document.addEventListener('click', function(event) {
    /**
     * Auto-close user dropdown saat user klik di luar tombol avatar.
     *
     * Logic:
     *   Jika target klik BUKAN tombol toggleUserMenu()
     *   DAN dropdown sedang terbuka
     *   → tambahkan class "hidden" ke #user-menu
     *
     * Return: void
     */
});


// Event: sinkronisasi multi-tab
window.addEventListener('storage', function(e) {
    /**
     * Jika tab lain melakukan login atau logout
     * (mengubah "user" atau "access_token" di localStorage),
     * update tampilan header di tab ini juga.
     *
     * Return: void
     */
    if (e.key === 'user' || e.key === 'access_token') updateHeaderUI();
});
```

---

## 4. RINGKASAN INPUT & OUTPUT

### Request Logout

| Bagian | Nilai |
|--------|-------|
| Method | `POST` |
| URL | `/api/auth/logout/` |
| Header | `Authorization: Bearer <token>` (opsional) |
| Body | kosong |

### Response (selalu 200)

| Field | Tipe | Nilai |
|-------|------|-------|
| `success` | bool | `true` |
| `message` | string | `"Logout berhasil."` |

---

## 5. KENAPA LOGOUT SELALU BERHASIL DI CLIENT

```
JWT = Stateless

Server TIDAK menyimpan:
  ✗ session table
  ✗ token blacklist
  ✗ refresh token di DB

Artinya:
  → Server tidak bisa "invalidasi" token
  → Logout = client menghapus token dari localStorage
  → Token lama masih valid secara kriptografis sampai exp-nya habis
  → Tapi karena sudah dihapus dari localStorage, tidak bisa dipakai lagi

Implikasi:
  → Meskipun fetch ke /api/auth/logout/ gagal (network error),
    logout TETAP terjadi karena token sudah dihapus dari client
  → Inilah menggunakan try/catch tapi tidak throw di catch
```

---

## 6. PERBEDAAN LOGOUT vs TOKEN EXPIRED

| Kondisi | Yang Terjadi |
|---------|-------------|
| User klik Logout | `logout()` → hapus localStorage → redirect `/` |
| Token expired (saat request) | `isAuthenticated()` return `false` → hapus localStorage |
| API return 401 | `_handleUnauthenticated()` → hapus localStorage → redirect `/?login=1` |
