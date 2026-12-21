# data — Ingestion

See ../docs/DATA.md. Raw downloads go in data/sources/ (gitignored); commit checksums + scripts only.

## OBDex → kg (Week 1)

```bash
docker compose -f infra/docker-compose.yml up -d postgres
export DATABASE_URL=postgresql://mechmind:mechmind_dev@localhost:5432/mechmind
(cd services/diag && uv run alembic upgrade head)                       # create kg schema
uv run --project services/diag python data/scripts/fetch_obdex.py       # pinned commit, checksum-verified
uv run --project services/diag python data/scripts/load_obdex_to_kg.py  # idempotent, ~10 s
```

Result at the pinned commit (`data/checksums/obdex.json`): 9,533 DTCs, 33,401 ranked causes,
24,416 code→component links, 46,824 related-code links, 26,762 symptom texts. Each load adds a
`kg.kg_version` row with these counts.

What is and isn't loaded:
- OBDex rows go into `kg.dtc*` tables and are replaced on each load.
- OBDex cause ids are only unique within a code ("wiring" means something different for each
  code), so they are **not** turned into engine faults automatically. W2 curation creates
  `kg.fault` rows and links them with `kg.fault_dtc` (`obdex_cause_id` records the mapping).
  Reloading OBDex never touches curated tables.
- OBDex symptoms are free text (`kg.dtc_symptom_text`); mapping them to the symptom vocabulary
  is later work.
- To bump OBDex: update the commit and file hashes in `data/checksums/obdex.json`, fetch, load.
