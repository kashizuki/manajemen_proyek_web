#!/bin/bash

echo "========================================"
echo "   ProManage - Aplikasi Manajemen Proyek"
echo "========================================"
echo ""

# Check if backend setup needed
if [ ! -d "backend/venv" ]; then
    echo "[1/4] Backend belum di-setup. Menjalankan setup..."
    cd backend
    chmod +x setup.sh
    ./setup.sh
    cd ..
else
    echo "[1/4] Backend sudah di-setup."
fi



echo ""
echo "[3/4] Memulai Backend Django..."
echo ""

# Start backend in background
cd backend
source venv/bin/activate
python manage.py runserver &
BACKEND_PID=$!
cd ..

sleep 3



echo ""
echo "========================================"
echo "   Aplikasi sedang running!"
echo "========================================"
echo ""
echo "Aplikasi: http://localhost:8000"
echo ""
echo "Tekan CTRL+C untuk stop semua server."
echo ""

# Wait for Ctrl+C
trap "kill $BACKEND_PID; exit" INT

# Open browser (optional)
sleep 5
if command -v xdg-open > /dev/null; then
    xdg-open http://localhost:8000
elif command -v open > /dev/null; then
    open http://localhost:8000
fi

# Keep script running
wait
