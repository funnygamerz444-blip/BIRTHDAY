#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
javac -encoding UTF-8 -d build BirthdayEngine.java
jar --create --file birthday-engine.jar --main-class BirthdayEngine -C build .
echo "Built java-engine/birthday-engine.jar"
