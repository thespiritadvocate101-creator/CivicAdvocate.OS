#!/usr/bin/env python3
import hashlib
import pathlib
import sys
from datetime import datetime, timezone

ledger_path = pathlib.Path(sys.argv[1]).resolve()
out_path = pathlib.Path(sys.argv[2]).resolve()

digest = hashlib.sha512(ledger_path.read_bytes()).hexdigest()
now_iso = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
entity_id = ledger_path.stem.replace(".", "_").replace("-", "_")

ttl = f"""@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:   <https://example.org/audit#> .

ex:{entity_id}_snapshot
    a prov:Entity ;
    ex:sha512 "{digest}" ;
    prov:wasDerivedFrom <file://{ledger_path}> ;
    prov:generatedAtTime "{now_iso}"^^xsd:dateTime .
"""

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(ttl, encoding="utf-8")
print(f"Wrote {out_path} (sha512={digest[:16]}...)")
