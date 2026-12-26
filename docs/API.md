# MechMind — API Contracts (v1 draft)

Source of truth will be the generated OpenAPI spec (`/openapi.json` on both core-api
and diag). This doc is the starting draft — update the spec, not this file, once code exists.

Conventions: JSON, `snake_case`, ISO-8601 UTC, money as integer paise (`amount_paise`), IDs are UUIDv7, errors as RFC 9457 problem+json with a stable `code` (429 adds `Retry-After`), `Idempotency-Key` header on all POSTs that create money or sync ops.

## core-api (public, JWT unless noted)

### Auth
| Method | Path | Body → Response |
|---|---|---|
| POST | `/v1/auth/session` | `{firebase_id_token}` → `{access_token, expires_in, user}` (public, rate-limited; `memberships[]` joins with tenancy) |
| GET | `/v1/me` | → `{id, phone, name, lang}` |
| POST | `/garages` | `{name, city, lang}` → garage (caller becomes OWNER) |
| POST | `/garages/{id}/invites` | `{phone, role}` → invite |

### Jobs & diagnosis
| Method | Path | Notes |
|---|---|---|
| POST | `/jobs` | `{vehicle:{make,model,year,fuel,odometer}, bay}` |
| GET | `/jobs?status=` | Owner: all; mechanic: own |
| POST | `/jobs/{id}/complaint` | `{transcript?, audio_key?, lang}` → `{symptom_candidates[]}` |
| POST | `/jobs/{id}/evidence` | `{kind: symptom|dtc|freeze|test_result, ref, value}` → latest `suggestion` |
| GET | `/jobs/{id}/session` | Full timeline: evidence + suggestions + audit |
| POST | `/jobs/{id}/confirm-fix` | `{fault_id?, free_text?, parts:[{name,qty}]}` |
| POST | `/jobs/{id}/escalate` | `{reason}` |

`suggestion` shape:
```json
{
  "step": 3,
  "hypotheses": [
    {"fault_id": "ignition_coil", "label": "Ignition coil (cyl 1)", "p": 0.71,
     "evidence": [{"kind":"dtc","ref":"P0301","direction":"supports"}]}
  ],
  "next_tests": [
    {"test_id":"coil_swap","label":"Swap coil 1 ↔ 2","minutes":10,"cost_paise":0,
     "eig":0.82,"outcomes":["misfire_moves","misfire_stays"]}
  ],
  "decision": "continue",              
  "safety": {"class":"S2","flags":[]},
  "versions": {"kg":"2026.12.01","engine":"0.3.0","prompt":"extract@4"}
}
```
`decision` ∈ `continue | recommend_repair | escalate`.

### Estimates
| Method | Path | Notes |
|---|---|---|
| POST | `/jobs/{id}/estimate` | Draft from confirmed fix + rate card |
| PATCH | `/estimates/{id}` | Edit lines |
| POST | `/estimates/{id}/explainer` | Generate hi/en explanation (calls diag) |
| POST | `/estimates/{id}/send` | → `{share_url, wa_me_url, expires_at}` |
| GET/PUT | `/rate-card` | CSV import via `POST /rate-card/import` |

### Customer (public, token in path, rate-limited)
| Method | Path |
|---|---|
| GET | `/c/{token}` → explainer + lines |
| POST | `/c/{token}/approve` `{line_ids[]}` |
| POST | `/c/{token}/pay` → `{payment_link_url}` |

### Webhooks & sync
| Method | Path | Notes |
|---|---|---|
| POST | `/webhooks/razorpay` | HMAC-SHA256 verify `X-Razorpay-Signature`; idempotent on event id |
| POST | `/sync` | `{ops:[{client_op_id, op, payload, created_at}]}` → `{applied[], rejected[]}` |
| POST | `/media/upload-url` | → pre-signed PUT URL |

## diag (internal, service token)

| Method | Path | Body → Response |
|---|---|---|
| POST | `/v1/extract` | `{text, lang}` → `{symptoms:[{id, span, confidence}], unmatched:[str]}` |
| POST | `/v1/diagnose` | `{vehicle, evidence:[…], config?:{tau_confirm, max_tests}}` → `suggestion` (above) |
| POST | `/v1/explain` | `{vehicle, confirmed_fault, evidence, audience: mechanic|customer, lang}` → `{text_md, citations:[{chunk_id, source, licence}]}` |
| GET | `/v1/vocab?since=` | Symptoms, DTC descriptions, tests, top-faults-per-DTC (offline cache) |
| POST | `/v1/sim/start` / `/v1/sim/{id}/test` | Virtual Car (public via core-api proxy, rate-limited) |
