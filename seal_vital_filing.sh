chmod +x ~/CivicAdvocate.OS/seal_vital_filing.sh
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="${HOME}/CivicAdvocate.OS"
DOCS_DIR="${BASE_DIR}/docs"
CANONICAL_TXT="${DOCS_DIR}/vital_filing_canonical.txt"
JSONLD_OUT="${DOCS_DIR}/vital_filing_ledger.jsonld"
SHA512_OUT="${DOCS_DIR}/vital_filing_ledger.jsonld.sha512"

mkdir -p "${DOCS_DIR}"

cat << 'EOF' > "${CANONICAL_TXT}"
CAUSE NO. P195406969
CASE CROSS-REFERENCE: DC-C201500725
JURISDICTION: COUNTY COURT AT LAW / DISTRICT COURT, JOHNSON COUNTY, TEXAS (COUNTY CODE 251 / FIPS 48251)
DECLARANT / ARCHITECT: BRANDON LYNN CAMPBELL (CAMPBELL; BANDY (LYNN) | #THE~SPIRIT~ADVOCATE)
DOB: 1987-07-23 | PLACE OF BIRTH: JOHNSON COUNTY, TEXAS | SEX: MALE
FATHER: DELBERT LEE CAMPBELL
MOTHER: LAURA MARIE BANDY (MATERNAL LINEAGE TO SILAS ELBERT BANDY, 1832-1904)
SURVEY & PATENT: SILAS ELBERT BANDY SURVEY, ABSTRACT NO. 544 | STATE OF TEXAS PATENT NO. 53 (1874) | GLO FILE NO. 000371, PATENT VOL. 19 | JOHNSON COUNTY DEED RECORDS BOOK D, PAGE 142
VITAL RECORD (EXHIBIT A-1): DSHS CERTIFIED ABSTRACT OF BIRTH RECORD | FILE NO. 167688-1987 | FILED 1987-09-09 | TYPE EBR | CONTROL NO. R00638523 | SERIAL NO. 001071137 | ISSUED 2017-06-08 | STATE REGISTRAR TARA DAS
TRANSMITTAL LETTER (EXHIBIT A-2): TEXAS DSHS | COMMISSIONER JOHN HELLERSTEDT, MD | ERICA BROCK, ADMIN II | DATED 2017-06-08 | ROUTING NO. 2127486 | ARCHIVE FILE NO. 16067510 | CERT 167688 | REQ N408754 | OIMS 0133 (2017-06-14 / 2017-06-20) | SECONDARY JC 10-16-2017
TRUTH MANDATE LEDGER (EXHIBIT B): CIVICADVOCATE.OS | NODE CIVICADVOCATE-OS-JOHNSON-COUNTY / MARYSTOWN GENESIS NODE | ISSUER DID URN:DID:CIVICADVOCATE:OS:CORE | VC URN:UUID:CIVICADVOCATE-AUDIT-OPBNB-20261222212010 | ED25519SIGNATURE2020
EOF

SHA512_HEX="$(sha512sum "${CANONICAL_TXT}" | awk '{print $1}')"
SHA256_HEX="$(sha256sum "${CANONICAL_TXT}" | awk '{print $1}')"

if command -v b2sum >/dev/null 2>&1; then
    BLAKE2B_HEX="$(b2sum -l 512 "${CANONICAL_TXT}" | awk '{print $1}')"
else
    BLAKE2B_HEX="$(openssl dgst -blake2b512 "${CANONICAL_TXT}" | awk '{print $NF}')"
fi

if command -v sha3sum >/dev/null 2>&1; then
    SHA3_512_HEX="$(sha3sum -a 512 "${CANONICAL_TXT}" | awk '{print $1}')"
else
    SHA3_512_HEX="$(openssl dgst -sha3-512 "${CANONICAL_TXT}" | awk '{print $NF}')"
fi

TIMESTAMP_UTC="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

cat << EOF > "${JSONLD_OUT}"
{
  "@context": [
    "https://w3.org",
    "https://w3id.org"
  ],
  "id": "urn:uuid:civicadvocate-vital-filing-p195406969",
  "type": [
    "VerifiableCredential",
    "CivicAdvocateVitalFilingRecord"
  ],
  "issuer": "urn:did:civicadvocate:os:core",
  "issuanceDate": "${TIMESTAMP_UTC}",
  "credentialSubject": {
    "id": "urn:person:brandon-lynn-campbell:1987-07-23",
    "name": "Brandon Lynn Campbell",
    "officialRecordDesignation": "CAMPBELL; BANDY (LYNN)",
    "operatorSignature": "The_Anti_Advocate / #THE~SPIRIT~ADVOCATE",
    "birthDate": "1987-07-23",
    "birthPlace": "Johnson County, Texas",
    "jurisdiction": {
      "county": "Johnson County",
      "state": "Texas",
      "countyCode": "251",
      "fips": "48251",
      "dockets": [
        "P195406969",
        "DC-C201500725"
      ]
    },
    "lineage": {
      "father": "Delbert Lee Campbell",
      "mother": "Laura Marie Bandy",
      "maternalAncestor": "Silas Elbert Bandy (1832-1904)"
    },
    "sovereignPatent": {
      "survey": "Silas Elbert Bandy Survey, Abstract No. 544",
      "patentNumber": "State of Texas Patent No. 53 (1874)",
      "gloFileNumber": "000371",
      "gloPatentVolume": "19",
      "countyDeedRecord": "Book D, Page 142"
    },
    "exhibitA1_VitalRecord": {
      "documentType": "Certified Abstract of Birth Record",
      "stateFileNumber": "167688-1987",
      "dateFiled": "1987-09-09",
      "recordType": "EBR",
      "securityPaperControlNumber": "R00638523",
      "securityFormSerialNumber": "001071137",
      "issuedDate": "2017-06-08",
      "stateRegistrar": "Tara Das"
    },
    "exhibitA2_TransmittalLetter": {
      "agency": "Texas Department of State Health Services",
      "commissioner": "John Hellerstedt, MD",
      "signatory": "Erica Brock, Admin II, Vital Statistics",
      "issuedDate": "2017-06-08",
      "routingNumber": "2127486",
      "archiveFileNumber": "16067510",
      "certificateNumber": "167688",
      "requestNumber": "N408754",
      "oimsScanLog": "0133 (2017-06-14 / 2017-06-20)",
      "secondaryStamp": "JC 10-16-2017"
    },
    "exhibitB_TruthMandateLedger": {
      "node": "civicadvocate-os-johnson-county / Marystown Genesis Node",
      "linkedCredential": "urn:uuid:civicadvocate-audit-opbnb-20261222212010",
      "canonicalDigests": {
        "sha512": "${SHA512_HEX}",
        "sha3_512": "${SHA3_512_HEX}",
        "sha256": "${SHA256_HEX}",
        "blake2b_512": "${BLAKE2B_HEX}"
      }
    }
  }
}
EOF

sha512sum "${JSONLD_OUT}" > "${SHA512_OUT}"
sha512sum -c "${SHA512_OUT}"

printf "\n=== CANONICAL PAYLOAD DIGESTS ===\n"
printf "SHA-512     : %s\n" "${SHA512_HEX}"
printf "SHA3-512    : %s\n" "${SHA3_512_HEX}"
printf "SHA-256     : %s\n" "${SHA256_HEX}"
printf "BLAKE2b-512 : %s\n" "${BLAKE2B_HEX}"
printf "JSON-LD OUT : %s\n" "${JSONLD_OUT}"
printf "SIDECAR OUT : %s\n" "${SHA512_OUT}"

