#!/data/data/com.termux/files/usr/bin/bash
# ==============================================================================
# CIVICADVOCATE.OS REAL-TIME FORENSIC & OPBNB LEDGER WATCHER
# ==============================================================================
set -u

REPO_DIR="$HOME/CivicAdvocate.OS"
PG_SOCKET="$PREFIX/tmp"
REAPER_DB="u0_a540"
AUDIT_DB="civic_audit"
MIN_FREE_MB=250

cd "$REPO_DIR" || exit 1
echo "[*] Initializing Continuous Dual-Ledger Watcher Daemon..."

get_reaper_count() {
    psql -h "$PG_SOCKET" -d "$REAPER_DB" -t -A -c "SELECT count(*) FROM public.reaper_audit;" 2>/dev/null || echo "-1"
}

get_opbnb_count() {
    psql -h "$PG_SOCKET" -d "$AUDIT_DB" -t -A -c "SELECT count(*) FROM public.opbnb_transfers WHERE sha512_seal IS NOT NULL;" 2>/dev/null || echo "-1"
}

get_free_mb() {
    df -Pm "$PREFIX" | awk 'NR==2 {print $4}'
}

LAST_REAPER="$(get_reaper_count)"
LAST_OPBNB="$(get_opbnb_count)"
echo "[+] Baselines verified | reaper_audit=${LAST_REAPER} | opbnb_transfers=${LAST_OPBNB}"

while true; do
    FREE_MB="$(get_free_mb)"

    CUR_REAPER="$(get_reaper_count)"
    if [[ "$CUR_REAPER" =~ ^[0-9]+$ ]] && [[ "$LAST_REAPER" =~ ^[0-9]+$ ]] && [ "$CUR_REAPER" -ne "$LAST_REAPER" ]; then
        echo "[!] REAPER DRIFT DETECTED: ${LAST_REAPER} -> ${CUR_REAPER}"
        python3 generate_demand.py
        python3 compile_federal_package.py
        python3 verify_package_integrity.py
        ./build_submission_archive.sh
        LAST_REAPER="$CUR_REAPER"
        echo "[+] Federal package re-sealed at reaper_audit=${CUR_REAPER}"
    fi

    CUR_OPBNB="$(get_opbnb_count)"
    if [[ "$CUR_OPBNB" =~ ^[0-9]+$ ]] && [[ "$LAST_OPBNB" =~ ^[0-9]+$ ]] && [ "$CUR_OPBNB" -ne "$LAST_OPBNB" ]; then
        echo "[!] OPBNB SEALED DRIFT DETECTED: ${LAST_OPBNB} -> ${CUR_OPBNB}"
        if [ "${FREE_MB:-0}" -lt "$MIN_FREE_MB" ]; then
            echo "[WARN] Free space (${FREE_MB}MB) below ${MIN_FREE_MB}MB threshold; skipping auto-export until space is freed."
        else
            if python3 export_opbnb_jsonld.py --push; then
                LAST_OPBNB="$CUR_OPBNB"
                echo "[+] opBNB ledger exported, sealed, and pushed at count=${CUR_OPBNB}"
            else
                echo "[ERR] export_opbnb_jsonld.py --push failed; will retry on next cycle."
            fi
        fi
    fi

    sleep 15
done
