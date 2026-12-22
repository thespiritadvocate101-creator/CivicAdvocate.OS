#!/data/data/com.termux/files/usr/bin/env bash
set -euo pipefail

LEDGER_DIR="${HOME}/civic_advocate_ledger/R00638523"
JSON_FILE="${LEDGER_DIR}/R00638523_canonical.json"
CSV_FILE="${LEDGER_DIR}/R00638523_ledger.csv"
HASH_FILE="${LEDGER_DIR}/R00638523.sha512"

mkdir -p "${LEDGER_DIR}"

python3 - << 'PYEOF' > "${JSON_FILE}"
import json

record = {
    "birth_date": "1987-07-23",
    "control_number": "R00638523",
    "document_type": "Certification of Vital Record (Genuine Abstract)",
    "issuing_authority": "State of Texas Vital Statistics",
    "jurisdiction": {
        "county": "Johnson County",
        "fips": "48251",
        "state": "Texas"
    },
    "ledger_system": "CivicAdvocate.OS",
    "lineage_anchors": {
        "maternal_surname_lock": "Jones",
        "paternal_line": "Delbert Lee Campbell",
        "paternal_root": "Silas Elbert Bandy (1832-1904)"
    },
    "node": "Marystown_Node",
    "registrant": "CAMPBELL; BANDY (LYNN)",
    "status": "LOCKED_ORIGIN",
    "subject_name": "Brandon Lynn Campbell",
    "survey_anchor": {
        "abstract": "Abstract 544",
        "county_record": "Book D, Page 142",
        "glo_file_number": "000371",
        "glo_patent_volume": "19",
        "patent_number": "State of Texas Patent #53",
        "patent_year": 1874,
        "survey_name": "Silas Elbert Bandy Survey"
    }
}

print(json.dumps(record, indent=2, sort_keys=True))
PYEOF

SHA512_DIGEST=$(sha512sum "${JSON_FILE}" | awk '{print $1}')
printf "%s  %s\n" "${SHA512_DIGEST}" "${JSON_FILE}" > "${HASH_FILE}"

cat << CSVEOF > "${CSV_FILE}"
control_number,registrant,birth_date,county,fips,abstract,survey_name,patent_no,glo_file,book_page,status,sha512
R00638523,CAMPBELL; BANDY (LYNN),1987-07-23,Johnson County,48251,Abstract 544,Silas Elbert Bandy Survey,State of Texas Patent #53,000371,"Book D, Page 142",LOCKED_ORIGIN,${SHA512_DIGEST}
CSVEOF

chmod 444 "${JSON_FILE}" "${CSV_FILE}" "${HASH_FILE}"
sha512sum -c "${HASH_FILE}"

printf "Ledger directory: %s\n" "${LEDGER_DIR}"
printf "Verified SHA-512: %s\n" "${SHA512_DIGEST}"
