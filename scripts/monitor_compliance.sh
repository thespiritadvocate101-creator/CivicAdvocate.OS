#!/data/data/com.termux/files/usr/bin/bash
# Forensic Compliance Monitor
set -euo pipefail

LOG_FILE="$HOME/CivicAdvocate.OS/registry/audit_log.json"
INQUIRY_DATE=$(grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}' "$LOG_FILE" | tail -1)
CURRENT_DATE=$(date +%Y-%m-%d)

D1=$(date -d "$INQUIRY_DATE" +%s)
D2=$(date -d "$CURRENT_DATE" +%s)
DAYS_ELAPSED=$(( (D2 - D1) / 86400 ))

echo "Compliance Monitoring: $DAYS_ELAPSED days elapsed."

if [ "$DAYS_ELAPSED" -ge 30 ]; then
    echo "ALERT: Compliance Latency detected. Triggering IRS Referral preparation."
    if command -v jq >/dev/null 2>&1; then
        TMP_FILE=$(mktemp)
        jq --arg dt "$CURRENT_DATE" --arg days "$DAYS_ELAPSED" \
           '.audit_entries += [{"date": $dt, "status": "ESCALATION_REQUIRED", "days_elapsed": ($days | tonumber)}]' \
           "$LOG_FILE" > "$TMP_FILE" && mv "$TMP_FILE" "$LOG_FILE"
    else
        echo "ERROR: jq not installed; skipping JSON append to preserve schema." >&2
        exit 1
    fi
fi
