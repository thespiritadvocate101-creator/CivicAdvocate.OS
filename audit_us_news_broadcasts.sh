#!/usr/bin/env bash
# ==============================================================================
# U.S. News Broadcasting Channel Auditor (Bash Edition - macOS & Linux)
# ==============================================================================
set -uo pipefail

OUTPUT_DIR="./news_audit_output"
TIMEOUT=12
MAX_ITEMS=25
KEYWORDS=""
USER_AGENT="USNewsBroadcastAuditor/1.0"

CHANNELS=(
  "ABC News|Broadcast Network|https://abcnews.com/abcnews/topstories"
  "CBS News|Broadcast Network|https://www.cbsnews.com/latest/rss/main"
  "NBC News|Broadcast Network|https://feeds.nbcnews.com/nbcnews/public/news"
  "PBS News|Public Broadcast|https://www.pbs.org/newshour/feeds/rss/headlines"
  "NPR News|Public Broadcast|https://feeds.npr.org/1001/rss.xml"
  "Fox News|Cable Network|https://moxie.foxnews.com/google-publisher/latest.xml"
  "MS NOW (MSNBC)|Cable Network|https://www.ms.now/feed"
)

usage() {
  echo "Usage: bash ./audit_us_news_broadcasts.sh [--keywords \"term1,term2\"] [--max-items 25] [--timeout 12] [--output-dir ./dir]"
  exit 0
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --output-dir) OUTPUT_DIR="$2"; shift 2 ;;
    --timeout)    TIMEOUT="$2"; shift 2 ;;
    --max-items)  MAX_ITEMS="$2"; shift 2 ;;
    --keywords)   KEYWORDS="$2"; shift 2 ;;
    -h|--help)    usage ;;
    *)            echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

if ! command -v curl >/dev/null 2>&1; then
  echo "Error: 'curl' is required but not installed." >&2
  exit 1
fi

mkdir -p "$OUTPUT_DIR"
TIMESTAMP_UTC="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
FILE_SLUG="$(date -u +"%Y%m%d_%H%M%S")"
SUMMARY_CSV="${OUTPUT_DIR}/news_audit_${FILE_SLUG}.csv"
HEADLINES_CSV="${OUTPUT_DIR}/news_headlines_${FILE_SLUG}.csv"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "timestamp_utc,channel,category,status,http_code,latency_ms,bytes,item_count,url,keyword_hits" > "$SUMMARY_CSV"
echo "timestamp_utc,channel,category,title" > "$HEADLINES_CSV"

IFS=',' read -r -a KW_ARRAY <<< "$KEYWORDS"

csv_escape() {
  local val="$1"
  val="${val//$'\r'/ }"
  val="${val//$'\n'/ }"
  val="${val//\"/\"\"}"
  printf '"%s"' "$val"
}

extract_titles() {
  local xml_file="$1"
  local limit="$2"

  awk -v max="$limit" '
    function emit() {
      gsub(/<!\[CDATA\[/, "", buf)
      gsub(/\]\]>/, "", buf)
      gsub(/^[ \t]+|[ \t]+$/, "", buf)
      gsub(/[ \t]+/, " ", buf)
      if (buf != "" && count < max) {
        print buf
        count++
      }
      buf = ""
    }
    BEGIN { in_item = 0; in_title = 0; count = 0; buf = "" }
    {
      gsub(/></, ">\n<")
      n = split($0, parts, "\n")
      for (i = 1; i <= n; i++) {
        line = parts[i]
        if (line ~ /<(item|entry)([ >]|$)/) { in_item = 1; continue }
        if (line ~ /<\/(item|entry)>/)      { in_item = 0; in_title = 0; continue }
        if (in_item && line ~ /<title[^>]*>/) {
          sub(/.*<title[^>]*>/, "", line)
          if (line ~ /<\/title>/) {
            sub(/<\/title>.*/, "", line)
            buf = line
            emit()
          } else {
            buf = line
            in_title = 1
          }
          continue
        }
        if (in_item && in_title) {
          if (line ~ /<\/title>/) {
            sub(/<\/title>.*/, "", line)
            buf = buf " " line
            in_title = 0
            emit()
          } else {
            buf = buf " " line
          }
        }
      }
    }
  ' "$xml_file"
}

printf "\nU.S. News Broadcasting Audit — %s\n" "$TIMESTAMP_UTC"
printf -- "====================================================================================\n"
printf "%-18s %-12s %-6s %-10s %-10s %-6s\n" "Channel" "Status" "Code" "Latency" "Bytes" "Items"
printf -- "------------------------------------------------------------------------------------\n"

ok_count=0
fail_count=0

for entry in "${CHANNELS[@]}"; do
  IFS='|' read -r name category url <<< "$entry"
  body_file="${TMP_DIR}/feed.xml"
  meta="$(curl -sS -L --max-time "$TIMEOUT" -A "$USER_AGENT" \
    -o "$body_file" -w "%{http_code}|%{time_total}|%{size_download}" "$url" 2>/dev/null)"
  curl_rc=$?

  if [[ $curl_rc -ne 0 || -z "$meta" ]]; then
    feed_status="NET_ERROR"
    http_code="-"
    latency_ms="-"
    bytes="0"
    item_count="0"
    kw_summary=""
    ((fail_count++))
  else
    IFS='|' read -r http_code time_total bytes <<< "$meta"
    latency_ms="$(awk -v t="$time_total" 'BEGIN { printf "%.0f", t * 1000 }')"

    if [[ "$http_code" -ge 200 && "$http_code" -lt 300 ]]; then
      feed_status="OK"
      ((ok_count++))
    else
      feed_status="HTTP_ERROR"
      ((fail_count++))
    fi

    titles_file="${TMP_DIR}/titles.txt"
    extract_titles "$body_file" "$MAX_ITEMS" > "$titles_file"
    item_count="$(wc -l < "$titles_file" | tr -d ' ')"

    while IFS= read -r title; do
      [[ -z "$title" ]] && continue
      printf "%s,%s,%s,%s\n" \
        "$(csv_escape "$TIMESTAMP_UTC")" \
        "$(csv_escape "$name")" \
        "$(csv_escape "$category")" \
        "$(csv_escape "$title")" >> "$HEADLINES_CSV"
    done < "$titles_file"

    kw_summary=""
    if [[ -n "$KEYWORDS" ]]; then
      for raw_kw in "${KW_ARRAY[@]}"; do
        kw="$(echo "$raw_kw" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
        [[ -z "$kw" ]] && continue
        hits="$(grep -iwoF "$kw" "$titles_file" | wc -l | tr -d ' ')"
        kw_summary="${kw_summary}${kw}=${hits};"
      done
    fi
  fi

  printf "%-18s %-12s %-6s %-10s %-10s %-6s\n" \
    "$name" "$feed_status" "$http_code" "${latency_ms} ms" "$bytes" "$item_count"

  if [[ -n "$kw_summary" ]]; then
    printf "   -> Keywords: %s\n" "$kw_summary"
  fi

  printf "%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n" \
    "$(csv_escape "$TIMESTAMP_UTC")" \
    "$(csv_escape "$name")" \
    "$(csv_escape "$category")" \
    "$(csv_escape "$feed_status")" \
    "$(csv_escape "$http_code")" \
    "$(csv_escape "$latency_ms")" \
    "$(csv_escape "$bytes")" \
    "$(csv_escape "$item_count")" \
    "$(csv_escape "$url")" \
    "$(csv_escape "$kw_summary")" >> "$SUMMARY_CSV"
done

printf "\nSummary: %d OK, %d failed\n" "$ok_count" "$fail_count"
printf "Saved audit summary : %s\n" "$SUMMARY_CSV"
printf "Saved headlines CSV : %s\n\n" "$HEADLINES_CSV"

[[ "$ok_count" -gt 0 ]] && exit 0 || exit 1
