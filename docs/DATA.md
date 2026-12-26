# MechMind — Data

## 1. Sources we use

| Source | What | Access | Licence | Used for |
|---|---|---|---|---|
| **OBDex** (github.com/foerbsnavi/OBDex) | ~9.5k generic DTCs with likelihood-ranked causes, symptoms, related codes | Git clone | CC0 data, MIT code | `kg.dtc`, seed `fault_dtc` / `fault_symptom` edges, retrieval |
| **NHTSA complaints** (`FLAT_CMPL.zip`, ~360 MB, 1995→) | Owner narrative `CDESCR`, component `COMPDESC`, make/model/year, mileage, crash/fire flags | Bulk download + api.nhtsa.gov | US federal public data (no explicit licence stated) | Fault priors by system, L1 weak-label eval, symptom phrasing |
| **NHTSA recalls** | Recall campaigns, components, consequence | Bulk / API | Same | Safety class hints, retrieval |
| **NHTSA manufacturer communications** (`MfrComms.txt`, was `TSBS.txt`) | NHTSA-written summaries (≤4k chars), components | Bulk only | Same | Known-issue retrieval, eval case seeds |
| **NHTSA vPIC** | VIN decoding | API | Same | Optional; Indian vehicles mostly unsupported → manual entry |
| **Wikibooks / Wikipedia** | General system explanations | Dumps | CC BY-SA | Explanations (attribute, share-alike) |
| **Team-written test procedures** | How to run each test, expected outcomes, time, cost | Authored + mechanic-reviewed | Ours (pick CC BY 4.0 for release) | `kg.test`, `test_outcome_prob`, retrieval — **this is the moat** |
| **Mechanic elicitation** | Likelihood adjustments, India-specific causes (E20, CNG retrofit) | Elicitation console | Ours, with consent | `fault_prior_adj`, edges |
| **Pilot sessions** | Confirmed fixes | Product | Ours, consented, anonymised | Learning loop, L2 gold set growth. None planned since 2026-12-26 |
| **Simulated garages and cases** | Invented profiles, interviews, 30 fault cases | `research/simulated/`, `eval/cases/l2-sim/` | Ours | Testing the software and the plan. Never `fault_prior_adj`, never gold |
| **KIT OBD-II dataset** (CC BY 4.0), **carOBD** (Toyota Etios) | Healthy-driving telemetry | Download | CC BY 4.0 / check repo | Virtual Car realism, demo PIDs — not fault labels |

## 2. Sources we must NOT use

| Source | Why |
|---|---|
| ALLDATA, MOTOR, Mitchell 1, Identifix, OEM service portals | Terms forbid copying/storing in retrieval systems/derivative works |
| iFixit content | Terms prohibit training AI models on it |
| Team-BHP, Reddit, forums | No licence; treat as unusable without permission |
| SAE J2012 text | Copyrighted; use OBDex's independent descriptions |
| Third-party "RC lookup"/VAHAN reseller APIs | Personal data via unofficial channels; DPDP risk |

## 3. Ingestion pipeline (`data/`)

```
data/
  sources/            # .gitignored raw downloads (checksums committed)
  scripts/
    fetch_obdex.py
    fetch_nhtsa.py          # complaints, recalls, mfr comms; verify checksums
    load_obdex_to_kg.py     # dtc, faults, edges with source='obdex'
    nhtsa_profile.ipynb     # field coverage, blanks ("N"/0 since 2021 = missing?)
    nhtsa_to_systems.py     # COMPDESC → 15–25 top-level systems (mapping table in yaml)
    extract_dtcs.py         # regex [PCBU][0-3][0-9A-F]{3} from CDESCR
    build_chunks.py         # contextual chunks → rag.chunk (+ embeddings)
  mappings/
    compdesc_to_system.yaml
    symptom_vocab.yaml      # id, en, hi, icon, synonyms (incl. Hinglish)
    india_known_issues.yaml # team-written, cited
```

Each loader is idempotent and writes `source` + `source_version` on every row. A `kg_version` row is bumped on every load.

## 4. Symptom vocabulary

~150 symptoms in v1, grouped by system. Each has `en`, `hi`, Hinglish synonyms
("jhatke", "pickup nahi", "dhuaan"), optional icon. The extract endpoint may *only*
return IDs from this list; unmatched phrases are logged for vocab growth.

## 5. Privacy & consent for pilot data

- Garage owner signs a one-page pilot consent (what's collected, how used, deletion on request)
- Customer phone numbers never leave core-api; never sent to LLMs
- Registration numbers masked (last 4 only) in anything exported
- Audio deleted after 90 days unless the mechanic opts in for the speech eval
- Released datasets contain only: vehicle make/model/year/fuel, symptoms, DTCs, tests, confirmed fault — no IDs, no free-text containing names
