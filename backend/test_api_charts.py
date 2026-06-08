"""
Test Script untuk API Endpoints Grafik & Timeline
Run dengan: python test_api_charts.py
"""
import requests
import json
from getpass import getpass

# Konfigurasi
BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def print_json(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))

def login():
    """Login dan dapatkan token"""
    print_header("LOGIN")
    email = input("Email: ").strip()
    password = getpass("Password: ")
    
    response = requests.post(
        f"{API_URL}/auth/login/",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            print("✅ Login berhasil!")
            print(f"User: {data['user']['nama']}")
            return data['token']
        else:
            print(f"❌ Login gagal: {data.get('error', 'Unknown error')}")
            return None
    else:
        print(f"❌ HTTP Error {response.status_code}")
        print(response.text)
        return None

def test_dashboard_stats(token):
    """Test endpoint dashboard stats"""
    print_header("TEST: Dashboard Stats")
    
    response = requests.get(
        f"{API_URL}/proyek/dashboard_stats/",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Dashboard stats berhasil diambil!")
        print("\n📊 Summary:")
        print(f"  - Total Projects: {data['summary']['total_projects']}")
        print(f"  - Total Works: {data['summary']['total_works']}")
        print(f"  - Total Activities: {data['summary']['total_activities']}")
        print(f"\n📈 Activities Progress: {data['activities']['percent']}%")
        print(f"  - Done: {data['activities']['done']}")
        print(f"  - Total: {data['activities']['total']}")
        print(f"\n📋 Status Distribution:")
        for status, count in data['portfolio']['status'].items():
            print(f"  - {status}: {count}")
        
        return data
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None

def test_project_list(token):
    """Test endpoint list proyek untuk mendapatkan ID"""
    print_header("TEST: Get Project List")
    
    response = requests.get(
        f"{API_URL}/proyek/",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        projects = response.json()
        print(f"✅ Ditemukan {len(projects)} proyek")
        
        if projects:
            print("\n📁 Daftar Proyek:")
            for i, p in enumerate(projects[:5], 1):  # Show first 5
                print(f"  {i}. {p['nama']} (ID: {p['id']})")
            return projects
        else:
            print("⚠️  Belum ada proyek. Buat proyek dulu untuk test timeline.")
            return []
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return []

def test_timeline(token, project_id):
    """Test endpoint timeline untuk project tertentu"""
    print_header(f"TEST: Timeline untuk Project ID: {project_id}")
    
    response = requests.get(
        f"{API_URL}/proyek/{project_id}/timeline/",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Timeline berhasil diambil!")
        print(f"\n📅 Project: {data['project_name']}")
        print(f"   Project ID: {data['project_id']}")
        print(f"\n📊 Timeline Data ({len(data['timeline'])} pekerjaan):")
        
        for work in data['timeline']:
            print(f"\n  🔹 {work['nama']}")
            print(f"     Tanggal: {work['tanggal_mulai']} s/d {work['tanggal_selesai']}")
            print(f"     Pelaksana: {work['pelaksana']}")
            print(f"     Lokasi: {work['lokasi']}")
            print(f"     Progress: {work['progres']}%")
        
        return data
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None

def test_project_detail(token, project_id):
    """Test endpoint detail project"""
    print_header(f"TEST: Project Detail ID: {project_id}")
    
    response = requests.get(
        f"{API_URL}/proyek/{project_id}/",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Project detail berhasil diambil!")
        print(f"\n📁 {data['nama']}")
        print(f"   Status: {data['status']}")
        print(f"   Progress: {data['progres']}%")
        print(f"   Jumlah Pekerjaan: {len(data.get('pekerjaan', []))}")
        return data
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None

def main():
    print("="*60)
    print("  TEST API ENDPOINTS - GRAFIK & TIMELINE")
    print("  ProManage Django Backend")
    print("="*60)
    
    # Step 1: Login
    token = login()
    if not token:
        print("\n❌ Test dibatalkan karena login gagal.")
        return
    
    # Step 2: Test Dashboard Stats
    stats = test_dashboard_stats(token)
    
    # Step 3: Get Project List
    projects = test_project_list(token)
    
    if not projects:
        print("\n⚠️  Tidak dapat test timeline karena belum ada proyek.")
        print("    Silakan buat proyek terlebih dahulu melalui web interface.")
        return
    
    # Step 4: Test Timeline untuk project pertama
    first_project_id = projects[0]['id']
    timeline_data = test_timeline(token, first_project_id)
    
    # Step 5: Test Project Detail
    detail_data = test_project_detail(token, first_project_id)
    
    # Summary
    print_header("SUMMARY")
    print("✅ Dashboard Stats:", "OK" if stats else "FAILED")
    print("✅ Project List:", "OK" if projects else "FAILED")
    print("✅ Timeline:", "OK" if timeline_data else "FAILED")
    print("✅ Project Detail:", "OK" if detail_data else "FAILED")
    
    print("\n" + "="*60)
    print("  Test selesai!")
    print("="*60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test dibatalkan oleh user.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
