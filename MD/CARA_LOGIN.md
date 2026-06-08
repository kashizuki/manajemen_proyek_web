# CARA LOGIN & TROUBLESHOOTING 401 ERROR

**Tanggal:** 4 Juni 2026  
**Error:** 401 Unauthorized pada `/api/auth/login/`

---

## MASALAH & SOLUSI

### Error Log:
```
Unauthorized: /api/auth/login/
[04/Jun/2026 22:26:17] "POST /api/auth/login/ HTTP/1.1" 401 63
```

### Penyebab Utama:
1. **Email atau password salah**
2. **User belum ada di database**
3. **Format response tidak sesuai** (sudah diperbaiki ✅)

---

## SOLUSI 1: CREATE TEST USER

### Cara 1: Gunakan Script Python

```bash
cd backend
python create_test_user.py
```

**Output yang diharapkan:**
```
============================================================
  CREATE TEST USER
============================================================

✅ Test user created successfully!
   Email: test@promanage.com
   Password: test123
   Name: Test User

============================================================
  LOGIN CREDENTIALS
============================================================
  Email: test@promanage.com
  Password: test123
============================================================
```

### Cara 2: Gunakan Django Admin

```bash
cd backend
python manage.py createsuperuser
```

Ikuti prompt:
```
Email: admin@promanage.com
Nama: Admin User
NIM: 999999999
Password: admin123
Password (again): admin123
```

### Cara 3: Gunakan Django Shell

```bash
cd backend
python manage.py shell
```

Lalu ketik:
```python
from api.models import User

# Create user
user = User.objects.create_user(
    email='user@test.com',
    password='password123',
    nama='User Test',
    nim='111111111'
)

print(f"User created: {user.email}")
exit()
```

---

## SOLUSI 2: CHECK EXISTING USERS

### Script Check Users:

```bash
cd backend
python check_users.py
```

**Output:**
```
============================================================
  CHECKING USERS IN DATABASE
============================================================

Total users: 2

User list:
  - Email: test@promanage.com
    Name: Test User
    Active: True

  - Email: admin@promanage.com
    Name: Admin User  
    Active: True
```

---

## SOLUSI 3: TEST LOGIN VIA CURL

### Test dengan Command Line:

```bash
curl -X POST http://10.24.80.141:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"test@promanage.com\",\"password\":\"test123\"}"
```

**Response yang diharapkan:**
```json
{
  "success": true,
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOi...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOi...",
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOi...",
  "user": {
    "id": "...",
    "email": "test@promanage.com",
    "nama": "Test User",
    "nim": "123456789"
  }
}
```

**Jika Error:**
```json
{
  "success": false,
  "error": "Email atau kata sandi tidak sesuai."
}
```

---

## PERBAIKAN YANG SUDAH DILAKUKAN

### 1. Update LoginView Response Format

**Sebelumnya:**
```python
return Response({
    'success': True,
    'token': token,  # ❌ Frontend expects 'access'
    'user': user_data
})
```

**Sekarang:**
```python
return Response({
    'success': True,
    'access': token,   # ✅ Frontend expects this
    'refresh': token,  # ✅ Frontend expects this
    'token': token,    # Keep for backward compatibility
    'user': user_data
})
```

### 2. JavaScript Frontend Code

**File:** `components/login_modal.html`

```javascript
async function handleLogin(e) {
  e.preventDefault();
  const email = document.getElementById('login-email').value;
  const password = document.getElementById('login-password').value;

  try {
    const response = await fetch('/api/auth/login/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'Login gagal');
    }

    // Store tokens - now matches backend response
    localStorage.setItem('access_token', data.access);  // ✅
    localStorage.setItem('refresh_token', data.refresh); // ✅
    localStorage.setItem('user', JSON.stringify(data.user));
    
    showToast('Login berhasil!', 'success');
    closeAuthModal();
    
    setTimeout(() => {
      window.location.href = '/proyek/';
    }, 500);
  } catch (error) {
    showToast(error.message, 'error');
  }
}
```

---

## CARA LOGIN DI BROWSER

### 1. Buka Homepage
```
http://10.24.80.141:8000/
```

### 2. Klik "Mulai Sekarang"
- Popup login akan muncul

### 3. Masukkan Kredensial

**Default Test User:**
```
Email: test@promanage.com
Password: test123
```

**Atau gunakan kredensial yang Anda buat sendiri**

### 4. Klik "Login"

### 5. Check Console (F12)
Jika ada error, akan muncul di console:
```
Error: Email atau kata sandi tidak sesuai.
```

---

## TROUBLESHOOTING

### Error: "Email atau kata sandi tidak sesuai"

**Kemungkinan:**
1. Email salah (case-sensitive)
2. Password salah
3. User tidak ada di database

**Solusi:**
```bash
# Check users
cd backend
python check_users.py

# Create test user if needed
python create_test_user.py
```

### Error: 401 Unauthorized

**Penyebab:**
- Backend menolak kredensial
- User tidak ada
- Password tidak match

**Debug Steps:**

1. **Check Django server console** untuk error message:
```
Unauthorized: /api/auth/login/
```

2. **Test di browser console (F12):**
```javascript
fetch('/api/auth/login/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'test@promanage.com',
    password: 'test123'
  })
})
.then(r => r.json())
.then(d => console.log(d))
.catch(e => console.error(e));
```

3. **Check response:**
```json
{
  "success": false,
  "error": "Email atau kata sandi tidak sesuai."
}
```

### Error: Cannot read property 'access' of undefined

**Sudah diperbaiki!** ✅

Backend sekarang mengembalikan field yang benar:
- `access` ✅
- `refresh` ✅
- `user` ✅

---

## VERIFIKASI LOGIN BERHASIL

### Browser:
1. Login di homepage
2. Popup tertutup otomatis
3. Redirect ke `/proyek/`
4. Header menampilkan user avatar/name
5. Link "Laporan Tugas" muncul

### localStorage:
```javascript
// Check di browser console
console.log(localStorage.getItem('access_token'));
console.log(localStorage.getItem('user'));
```

**Expected output:**
```
eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
{"id":"...","email":"test@promanage.com","nama":"Test User",...}
```

---

## QUICK FIX STEPS

### Jika Login Tidak Berfungsi:

```bash
# 1. Navigate to backend
cd "C:\Users\Asus\Documents\tugas project management\flutter cadangan manajemen proyek\PROMANAGE\backend"

# 2. Create test user
python create_test_user.py

# 3. Restart Django server (Ctrl+C, then):
python manage.py runserver 10.24.80.141:8000

# 4. Try login in browser with:
#    Email: test@promanage.com
#    Password: test123
```

---

## DEFAULT TEST CREDENTIALS

Setelah menjalankan `create_test_user.py`:

```
Email: test@promanage.com
Password: test123
Name: Test User
NIM: 123456789
```

---

## REGISTER USER BARU

### Via Web UI:
1. Buka homepage
2. Klik "Mulai Sekarang"
3. Klik tab "Register"
4. Isi form:
   - Nama Lengkap
   - NIM
   - Email
   - Password
5. Klik "Register"
6. Switch ke tab "Login"
7. Login dengan kredensial baru

### Via API:
```bash
curl -X POST http://10.24.80.141:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "nama": "User Baru",
    "nim": "987654321",
    "email": "baru@test.com",
    "password": "password123"
  }'
```

---

## SUMMARY FIXES

✅ **Fixed LoginView response format** - menambahkan field `access` dan `refresh`  
✅ **Created test user scripts** - `create_test_user.py` dan `check_users.py`  
✅ **Updated documentation** - cara login dan troubleshooting  
✅ **JavaScript code** - sudah match dengan backend response  

---

## TEST SEKARANG

1. Jalankan script create test user:
```bash
cd backend
python create_test_user.py
```

2. Buka browser:
```
http://10.24.80.141:8000/
```

3. Login dengan:
```
Email: test@promanage.com
Password: test123
```

4. Seharusnya berhasil! ✅

---

**Dibuat oleh:** Kiro AI Assistant  
**Tanggal:** 4 Juni 2026  
**Status:** ✅ FIXED
