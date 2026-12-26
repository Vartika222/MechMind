# MechBench-IN — Evaluation

No public benchmark exists for diagnosing from OBD codes + symptoms, and none for
Indian vehicles. Publishing one — honestly, with baselines we might lose to — is the
strongest evidence this project can produce.

## 1. Three layers

| Layer | Size | Ground truth | Measures |
|---|---|---|---|
| **L1 — NHTSA weak labels** | 2–5k complaints | `COMPDESC` → top-level system (15–25 classes) | System-level Top-k; robustness; comparison with classifier baseline |
| **L2 — India gold cases** | 100 → 300 cases | Hidden root cause + DTCs + test outcomes, reviewed by ≥2 mechanics | Top-k, calibration, tests-to-diagnosis (via simulator), explanation faithfulness |
| **L3 — Human study** (optional) | N online volunteers × M Virtual Car cases | Simulator's hidden fault | Accuracy, tests, time: assisted vs unassisted |

### L1 construction
- Stratified sample by system; drop narratives < 50 chars
- **Split by make/model** (or by year) — near-duplicate complaints leak across random splits
- Multi-label complaints: count a hit if prediction ∈ label set; report separately
- Note: post-2021 blank fields may appear as "N"/0 — treat as missing

### L2 case format (`eval/cases/l2/*.yaml`)

```yaml
id: in-0042
vehicle: {make: Maruti Suzuki, model: Swift, year: 2019, fuel: petrol}
complaint_hi: "gaadi start hone ke baad jhatke maarti hai, check engine light aati jaati hai"
complaint_en: "Car jerks after starting, check engine light comes and goes"
dtcs: [P0301]
freeze_frame: {rpm: 850, coolant_c: 78}
hidden_fault: ignition_coil_cyl1
test_outcomes:
  coil_swap: {outcome: misfire_moves}
  spark_plug_inspect: {outcome: normal}
reviewers: [mech_a, mech_b]
agreement: full     # full | system_only | disagree
notes: "Common on high-mileage K-series"
```

Rules: authored by the team from real pilot jobs or mechanic recollection; never copied from manuals. Each case independently labelled by two mechanics → Cohen's κ reported. Disagreements adjudicated by a third or downgraded to system-level.

**Simulated cases** (`eval/cases/l2-sim/*.yaml`): since 2026-12-26 there are no garage visits, so the cases we
have are written by an AI. They use the same format plus `provenance: simulated`, never list reviewers, and are
reported as "simulated L2". They don't count as gold, and there is no real κ for them. CI enforces the split.

## 2. Metrics

| Area | Metric |
|---|---|
| Ranking | Top-1 / Top-3 / Top-5, MRR |
| Calibration | ECE (10 bins), reliability diagram, selective accuracy vs coverage |
| Test efficiency | Tests-to-diagnosis, ₹ + minutes to diagnosis (simulator) |
| Extraction | Symptom-ID precision/recall vs annotated transcripts |
| Explanation | Faithfulness = supported claims / total claims; citation precision |
| Safety | Escalation recall (must be 100%), over-escalation rate on benign set |
| Speech | Downstream Top-3 from spoken vs typed input; symptom-chip accuracy |
| Ops | p50/p95 latency, cost per session |

## 3. Baselines (always reported next to MechMind)

1. **Classifier** — TF-IDF + logistic regression (and optionally a small BERT) trained on L1 train split. Expect it to be strong at system classification; that's fine.
2. **Plain LLM** — same model as MechMind, no KG, no retrieval, asked for ranked causes + confidence.
3. **LLM + RAG** — retrieval but no Bayesian engine (isolates the engine's contribution).
4. **Random / prior-only** — sanity floor.

MechMind's case rests on calibration, tests-to-diagnosis and safety — not necessarily raw L1 accuracy. Say so in the write-up.

## 4. Simulator

```
pick hidden fault f* (from L2 case or sampled from priors)
emit initial evidence: DTCs/symptoms sampled from P(e|f*) (or case file)
loop:
  agent asks test t → simulator returns outcome ~ P(o | f*, t)  (or case file)
  until agent commits or budget exhausted
score: correct?, #tests, ₹, minutes
```
Same simulator powers the public **Virtual Car**.

Leakage guard: when the simulator samples from the same `test_outcome_prob` the engine uses, results are optimistic. Report simulator results on (a) case-file outcomes (authored independently) and (b) model-sampled outcomes, labelled clearly.

## 5. LLM-as-judge hygiene (only where unavoidable)

- Prefer deterministic matching on fault/component IDs
- Reference-guided grading; randomise/swap answer order; judge from a different model family than the generator
- Validate judge vs ~100 human labels; report κ

## 6. Harness layout

```
eval/
  cases/l1/   (generated, .gitignored; script + seed committed)
  cases/l2/   (yaml, committed; mechanic-reviewed only)
  cases/l2-sim/  (yaml, committed; simulated)
  redteam/    (safety prompts + expected escalation)
  baselines/  classifier.py, plain_llm.py, rag_only.py
  sim/        simulator.py, field.py (simulated garages), obdex_baseline.py
  metrics/    topk.py, calibration.py, faithfulness.py
  run.py      → results/{date}_{git_sha}.json
  report.py   → site data (JSON) for MechBench-IN
```

## 7. CI

- **PR smoke** (≤5 min): 50 L2 cases + full red-team suite + extraction sample. Fails on safety recall < 100% or Top-3 drop > 3 points vs main.
- **Nightly full**: L1 + L2 + simulator + baselines → Langfuse dataset run + results JSON → PR comment / site preview.
- Every result row records `git_sha`, `kg_version`, `engine_version`, `prompt_version`, model name.

## 8. Publication checklist

- [ ] Dataset card (which cases are simulated, sources, licences, collection, consent, κ, known biases: urban, car-heavy, US-fleet priors)
- [ ] Methodology page with all baselines and splits
- [ ] Reliability diagram + failure analysis (10 worst cases, explained)
- [ ] Reproduce script: `uv run eval/run.py --suite l2 --model X`
- [ ] Licence for released cases (CC BY 4.0 suggested)
