#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
echo "[INFO] Stop the old port 8002 process first."
echo "[INFO] Cleaning stale classes and starting evaluation service..."
./gradlew clean bootRun
