## Canonical Identity & Namespace Mapping

- **Primary Identity:** CivicAdvocate.OS — Truth Mandate Ledger
- **Author / Maintainer:** Brandon Lynn Campbell (The Spirit Advocate, GitHub: `thespiritadvocate101-creator`)
- **Runtime & Dashboard Repo:** `thespiritadvocate101-creator/CivicAdvocate.OS`
- **Audit Evidence Repo:** `TruthMandate_Evidence`
- **Core Code & CLI Prefix:** `caos` (`caos-verify`, `caos-seal`, `caos-status`, `caos-monitor`)
- **Ledger Sub-Alias:** `tml` (evidence-layer alias only; not a separate top-level brand)
- **Attribution Graph:** `docs/person.jsonld` (`schema.org/Person`)

| Surface | Canonical Identifier | Notes |
| :--- | :--- | :--- |
| Titles & Docs | `CivicAdvocate.OS: Truth Mandate Ledger` | Primary discovery anchor |
| Python Module | `civic_advocate_os.truth_mandate` | Scoped under runtime package |
| Supervision | `caos-*` (`runit` / Termux) | Preserves existing daemon units |
| Integrity Proof | SHA-512 sidecars (`.sha512`, `chmod 0400`) | Three-way parity target |
