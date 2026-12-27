# CivicAdvocate.OS & The Truth Mandate Ledger

![Verification](https://img.shields.io/badge/integrity-SHA--512-blue)
![Schema](https://img.shields.io/badge/schema-JSON--LD-brightgreen)
![CRS](https://img.shields.io/badge/CRS-EPSG%3A2276-orange)
![Dependencies](https://img.shields.io/badge/runtime-zero--trust-lightgrey)

**CivicAdvocate.OS** is an independent, open-source auditing framework built to verify public records, environmental compliance data, and ledger integrity through reproducible mathematics rather than institutional trust.

The **Truth Mandate Ledger** serves as its immutable evidence layer—a tamper-evident system designed to preserve public records and geospatial audits with cryptographically verifiable fingerprints.

---

## Core Architecture

- **Tamper-Evident Verification:** Every audited record and manifest is locked with **SHA-512** digital fingerprints, append-only JSONL hash chains (`ledger_chain.jsonl`), and read-only storage protections (`chmod 0400`) so any post-publication alteration is immediately detectable.
- **Geospatial & Environmental Auditing:** Reconciles official Texas General Land Office (GLO) survey polygons with county appraisal parcel data (`EPSG:2276`) and public federal datasets to track environmental compliance and land-use records.
- **Local-First Pipeline:** Powered by PostgreSQL, Python (`cryptography`), GDAL/OGR, and automated background monitors operating in a lightweight Linux environment.
- **Zero-Trust Public Dashboards:** Static HTML and **JSON-LD** (`schema.org`) dashboards deployed via GitHub Pages allow anyone to verify `masterStateRoot` digests and three-way parity directly in their browser using local Web Crypto APIs, with zero external tracking or third-party dependencies (`connect-src 'none'`).

## Active Milestones

- **Three-Way Ledger Parity:** Synchronized and verified SHA-512 parity across local repositories, live GitHub Pages, and embedded dashboard data (`opbnb_ledger.jsonld`) covering 2,413 transfers across blocks `193809094` to `221141070`.
- **Vital Record Filing Ledger:** Verified 3-way SHA-512 parity for `vital_filing_ledger.jsonld` (`urn:uuid:civicadvocate-vital-filing-p195406969`) covering dockets `P195406969` and `DC-C201500725`.
- **Spatial Audit Publications:** Published cryptographically verified land and parcel reconciliations for Abstract 544 (Silas Elbert Bandy Survey) and Abstract 545 in Johnson County, Texas.
- **Automated Verification Workflows:** Continuous GitHub Actions pipelines handle SHA-512 ledger verification, JSON-LD publication, and static dashboard deployment.

## Developer

**Brandon Lynn Campbell** — Manual machinist, craftsman, and independent developer focused on non-partisan civic auditing and cryptographic accountability.
