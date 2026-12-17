#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

REPO_DIR="$HOME/CivicAdvocate.OS"
MAX_BYTES=$((10 * 1024 * 1024)) # 10 MB cap per log

echo "=== Service Health ($(date -Iseconds)) ==="
for svc in "$PREFIX/var/service/"*; do
  [ -e "$svc" ] && sv status "$svc"
done

echo "=== Log Size & Error Scan ==="
find "$REPO_DIR" -maxdepth 2 -name "*.log" -type f | while read -r logfile; do
  size=$(wc -c < "$logfile")
  if [ "$size" -gt "$MAX_BYTES" ]; then
    echo "[WARN] Rotating oversized log: $logfile ($size bytes)"
    tail -n 500 "$logfile" > "${logfile}.tmp" && mv "${logfile}.tmp" "$logfile"
  fi
  grep -iE "error|fail|exception|signal 9|killed" "$logfile" | tail -n 3 || true
done
