#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
pkg update -y
pkg install python openjdk-17 php -y
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/generate_assets.py
bash java-engine/build.sh
printf '\nSetup complete. Run: python app.py\nOpen: http://localhost:2000\nPassword: jiha\n'
