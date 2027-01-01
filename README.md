# CivicAdvocate.OS

**Developer:** Brandon Lynn Campbell (*The Spirit Advocate*)  
**Repository:** `thespiritadvocate101-creator/CivicAdvocate.OS`  
**Focus:** Non-partisan public record verification, geospatial reconciliation, and cryptographic ledger integrity.

![Ledger Verification](https://github.com/thespiritadvocate101-creator/CivicAdvocate.OS/actions/workflows/verify_ledger.yml/badge.svg)

---

## Overview

**CivicAdvocate.OS** is an open-source, local-first civic auditing framework built to ingest, validate, and cryptographically anchor public records, environmental compliance datasets, and geospatial parcel data without relying on opaque cloud backends or mutable state.

Paired with **The Truth Mandate Ledger** (`TruthMandate_Evidence`), the platform enforces **three-way SHA-512 parity verification** across local repository artifacts, live GitHub Pages deployments, and embedded single-file static HTML dashboards.

---

## Core Architecture & Stack

* **Local-First Execution Environment:** Linux/Termux (`com.termux`) running `zsh`, `bash`, and `runit` background services (`sv`), including `audit_ledger_daemon`, `arbitrum-worker`, `ledger-monitor`, and `crond`.
* **Storage & Indexing:** PostgreSQL (`civicadvocate_db`) alongside append-only JSONL hash chains (`ledger_chain.jsonl`) and read-only file protections (`chmod 0400`).
* **Data Validation & Semantics:** JSON-LD (`schema.org`), SHACL validation, `jq`, and Python automation pipelines.
* **Cryptographic Verification:** SHA-512 checksums (`.sha512` sidecar digests) verified via automated GitHub Actions workflows (`Verify Master Ledger Integrity`, `Forensic Audit Ledger Verification`, `SHA-512 Audit Ledger Verification`, and `verify_ledger.yml`).
* **Zero-Trust Presentation:** Standalone single-file static HTML/JSON-LD dashboards (`dashboard.html`) built with strict Content Security Policies (`connect-src 'none'`).
* **Geospatial Processing:** GDAL/OGR pipelines operating in `EPSG:2276` (Texas North Central, US Survey Foot).
* **Automation & Tooling:** Git, GitHub CLI (`gh`), atomic `mktemp`/`mv` sitemap updates, and `~/bin/caos-daily-push` routing.

---

## Verified Milestones & Audit Scope

### 1. The Truth Mandate Ledger (`opbnb_ledger.jsonld`)
* **Dataset Coverage:** 3,598 verified opBNB transfers spanning blocks `193809094` through `221553876`.
* **Audit Identifier:** `urn:uuid:civicadvocate-audit-opbnb-20261228055503`.
* **Parity Verification:** Three-way SHA-512 parity verified across local repository files, live GitHub Pages, and embedded dashboard data via `./verify_live_ledger.sh` (as of December 28, 2026).

### 2. Geospatial Parcel & Survey Audits
* **Jurisdiction:** Johnson County, Texas (`EPSG:2276`).
* **Scope:** Cryptographically verified spatial audit ledgers and county appraisal parcel reconciliations covering **Abstract 544 (Silas Elbert Bandy Survey)** and **Abstract 545**, published under `TruthMandate_Evidence` (December 2026).

### 3. Vital Filing Ledger
* **Artifact:** `docs/vital_filing_ledger.jsonld`.
* **Verification:** Three-way SHA-512 parity checks managed via `check_vital_parity.sh`.

### 4. Environmental Compliance API Workflows
* **Source:** U.S. EPA ECHO Clean Water Act endpoints (`get_facilities` and `get_qid`).
* **Scope:** Automated Bash/`curl`/`jq` queries retrieving 3,304 Texas facility records for public-record auditing.

---

## Quick Verification

To verify three-way SHA-512 parity for the live ledgers locally:

```bash
# Verify opBNB ledger parity across local, .sha512 sidecar, and live GitHub Pages
./verify_live_ledger.sh

# Verify vital filing ledger parity
./check_vital_parity.sh




```

---

## About the Developer

**Brandon Lynn Campbell** (*The Spirit Advocate*) is a Texas-based independent software developer, non-partisan civic auditor, and manual machinist. Applying the same tolerance discipline used in precision manual metalworking to public-record verification, his work prioritizes primary-source evidence, literal definitions, and deterministic cryptographic auditing over probabilistic summaries.

[![SHA-512 Audit Ledger Verification](https://github.com/thespiritadvocate101-creator/CivicAdvocate.OS/actions/workflows/verify_sha512.yml/badge.svg?event=workflow_dispatch)](https://github.com/thespiritadvocate101-creator/CivicAdvocate.OS/actions/workflows/verify_sha512.yml)

## Canonical Metadata

See [Canonical Identity & Namespace Mapping](docs/metadata_block.md) for the primary discovery anchor, `caos` / `tml` namespace rules, and SHA-512 sidecar target.

### Disambiguation

CivicAdvocate.OS is an independent project and is **not affiliated with** similarly named civic-tech or legal initiatives:

* **Civic OS (`civic-os.org`)** — An AGPL-licensed low-code/no-code operations platform (L3C formed in 2024) for small governments and nonprofits.
* **CivicOS Institute (`civicos-institute.org`)** — A privacy-first nonprofit publishing Apache 2.0 specifications (*Open Civic Specifications v2.0*), policy research, and AI literacy materials.
* **CivicOS by OCN Technology (`ocn.technology`)** — A commercial AI-native workflow layer for UK local council constitutions and committee management.
* **Other CivicOS / Civic Advocate entities** — Including **The Civic Advocate** (disability representation), **Civic Advocates** (private law firm), **CCSP CivicOS** (candidate compliance pilot), **CivicOS™ by Jagavi**, and unrelated static prototypes such as `publicinnovation/civicos`.
