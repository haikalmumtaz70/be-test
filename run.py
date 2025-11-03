#!/usr/bin/env python3
"""
Entry-point untuk menjalankan aplikasi Flask dalam mode development.

Pastikan file ini berada di root project agar `flask run` otomatis
menggunakannya sebagai FLASK_APP.

Usage (development):
    # Windows PowerShell
    $env:FLASK_APP="run.py"
    $env:FLASK_ENV="development"
    python run.py

    # Linux / macOS / GitBash
    export FLASK_APP=run.py
    export FLASK_ENV=development
    python run.py

Usage (production):
    gunakan WSGI server seperti gunicorn atau uwsgi, contoh:
        gunicorn -k gevent -w 4 run:app

Modifikasi yang dilakukan:
    1. monkey.patch_all()       – Mengubah stdlib Python agar non-blocking.
    2. patch_psycopg()          – Membuat driver psycopg2 greenlet-friendly.
    3. create_app()             – Factory function dari modul app/__init__.py.
    4. app.run(...)             – HANYA untuk development; auto-reload aktif
                                   ketika debug=True (FLASK_ENV=development).
"""

# ---------------------------------------------------------------
# PATCHING HARUS BERADA DI BAGIAN PALING ATAS (sebelum import lain)
# ---------------------------------------------------------------
from gevent import monkey

monkey.patch_all()  # WAJIB di paling atas

# from psycogreen.gevent import patch_psycopg

# patch_psycopg()

# ---------------------------------------------------------------
# Inisialisasi aplikasi Flask
# ---------------------------------------------------------------
from app import create_app
from app.core import Config
from app.helpers import json_logger

json_logger.info("Starting Flask application", extra={"env": Config.FLASK_ENV})

app = create_app()

# ---------------------------------------------------------------
# Jalankan server (hanya saat dieksekusi langsung, bukan di-impor)
# ---------------------------------------------------------------
if __name__ == "__main__":
    json_logger.info(
        "Flask development server starting",
        extra={
            "host": "0.0.0.0",
            "port": Config.PORT,
            "debug": Config.FLASK_ENV == "development",
            "env": Config.FLASK_ENV,
        },
    )

    # Auto-reload aktif karena debug=True ketika FLASK_ENV=development
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.FLASK_ENV == "development")
