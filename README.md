# CivicAdvocate.OS & The Truth Mandate Ledger

![Verification](https://img.shields.io/badge/integrity-SHA--512-blue)
![Schema](https://img.shields.io/badge/schema-JSON--LD-brightgreen)
![CRS](https://img.shields.io/badge/CRS-EPSG%3A2276-orange)
![Dependencies](https://img.shields.io/badge/runtime-zero--trust-lightgrey)
[![Verify and Publish Ledger](https://github.com/thespiritadvocate101-creator/CivicAdvocate.OS/actions/workflows/verify_ledger.yml/badge.svg?branch=main&event=push)](https://github.com/thespiritadvocate101-creator/CivicAdvocate.OS/actions/workflows/verify_ledger.yml)

**CivicAdvocate.OS** is an independent, open-source auditing framework built to verify public records, environmental compliance data, and ledger integrity through reproducible mathematics rather than institutional trust.

The **Truth Mandate Ledger** serves as its immutable evidence layer—a tamper-evident system designed to preserve public records and geospatial audits with cryptographically verifiable fingerprints.

---

## Core Architecture

- **Tamper-Evident Verification:** Every audited record and manifest is locked with **SHA-512** digital fingerprints, append-only JSONL hash chains (`ledger_chain.jsonl`), and read-only storage protections (`chmod 0400`) so any post-publication alteration is immediately detectable.
- **Geospatial & Environmental Auditing:** Reconciles official Texas General Land Office (GLO) survey polygons with county appraisal parcel data (`EPSG:2276`) and public federal datasets to track environmental compliance and land-use records.
- **Local-First Pipeline:** Powered by PostgreSQL, Python (`cryptography`), GDAL/OGR, and automated background monitors operating in a lightweight Linux environment.
- **Zero-Trust Public Dashboards:** Static HTML and **JSON-LD** (`schema.org`) dashboards deployed via GitHub Pages allow anyone to verify `masterStateRoot` digests and three-way parity directly in their browser using local Web Crypto APIs, with zero external tracking or third-party dependencies (`connect-src 'none'`).

## Active Milestones

- **Three-Way Ledger Parity:** Synchronized and verified SHA-512 parity across local repositories, live GitHub Pages, and embedded dashboard data (`opbnb_ledger.jsonld`) covering 2,488 transfers across blocks `193809094` to `221160275`.
- **Vital Record Filing Ledger:** Verified 3-way SHA-512 parity for `vital_filing_ledger.jsonld` (`urn:uuid:civicadvocate-vital-filing-p195406969`) covering dockets `P195406969` and `DC-C201500725`.
- **Spatial Audit Publications:** Published cryptographically verified land and parcel reconciliations for Abstract 544 (Silas Elbert Bandy Survey) and Abstract 545 in Johnson County, Texas.
- **Automated Verification Workflows:** Continuous GitHub Actions pipelines handle SHA-512 ledger verification, JSON-LD publication, and static dashboard deployment.

## Developer

**Brandon Lynn Campbell** — Manual machinist, craftsman, and independent developer focused on non-partisan civic auditing and cryptographic accountability.

- **opBNB Ledger Milestone:** 2,988 transfers across blocks `193809094 -> 221281472` (`urn:uuid:civicadvocate-audit-opbnb-20261228055503`, SHA-512 `03f4e2ad26a7318dd9279eaf55d6dc8ec28585c3ec71d46ac0b0df9e30f9083293d9ecb144e7ad0e55145a31964c46c71319633a312a07814164aee202984b27`).

## How to Verify & Cite

- **Author / Architect:** Brandon Lynn Campbell (`thespiritadvocate101-creator`)
- **Local & Live Parity Check:** `./verify_ledger.sh` and `./verify_live_ledger.sh`
- **Bound Manifest:** `earmark_routing_manifest.json` (seal `6b5b465be87f7aa80045f7985622fb50c4f1a287ca3a4d470aaa27a4d183bc6a8aff04ccb168faf097ce5ec9a553e14a5ad1b87bfb35ed07c592296bcf5a8a90`)
- **Vital Filing Ledger:** `docs/vital_filing_ledger.jsonld` (SHA-512 `05ab96b6e5c263e737ea6966f53bfda2022ec2d3f338c7013ae9d31a44ca09eb9d5331e8cb5b6c58530a6cc2c0d1ec319f3d96372a362de7f47e4cd37b7d5f41`)
