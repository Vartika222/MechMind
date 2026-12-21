"""Knowledge graph schema (docs/ARCHITECTURE.md §3.1).

Two layers:
- OBDex layer (dtc, dtc_cause, dtc_component, dtc_related, dtc_symptom_text): loaded
  as-is from OBDex (CC0) by data/scripts/load_obdex_to_kg.py. Reloads replace it.
- Engine layer (fault, symptom, test, edges, priors): curated by the team with mechanics.
  Empty until W2 curation. Reloading OBDex never touches it.

Revision ID: 0001
Revises:
Create Date: 2026-12-22
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SOURCE_CHECK = "source IN ('obdex', 'nhtsa', 'team', 'mechanic_elicited', 'learned')"

UPGRADE = f"""
CREATE TABLE kg.kg_version (
    id             bigserial PRIMARY KEY,
    created_at     timestamptz NOT NULL DEFAULT now(),
    source         text NOT NULL CHECK ({SOURCE_CHECK}),
    source_version text NOT NULL,
    row_counts     jsonb NOT NULL DEFAULT '{{}}'::jsonb,
    note           text
);

-- OBDex layer -------------------------------------------------------------

CREATE TABLE kg.dtc (
    code                 text PRIMARY KEY CHECK (code ~ '^[PBCU][0-3][0-9A-F]{{3}}$'),
    category             text NOT NULL
                         CHECK (category IN ('powertrain', 'body', 'chassis', 'network')),
    system               text NOT NULL,
    title_en             text NOT NULL,
    title_hi             text,
    description_en       text,
    mil                  boolean,
    emissions_relevant   boolean,
    drive_cycle_required boolean,
    limp_mode_possible   boolean,
    repair_difficulty    text CHECK (repair_difficulty IN ('easy', 'medium', 'hard', 'shop_only')),
    diy_possible         boolean,
    est_hours_min        numeric(5, 2),
    est_hours_max        numeric(5, 2),
    reviewed             date,
    source               text NOT NULL CHECK ({SOURCE_CHECK}),
    source_version       text NOT NULL
);
CREATE INDEX dtc_system_idx ON kg.dtc (system);

-- OBDex common_causes: likelihood is P(cause | code) as judged by OBDex, ranked within a code.
-- Cause ids are only unique per code ("wiring" means different wiring for each code),
-- so they are not engine faults. W2 curation maps them to kg.fault via fault_dtc.obdex_cause_id.
CREATE TABLE kg.dtc_cause (
    dtc_code       text NOT NULL REFERENCES kg.dtc (code) ON DELETE CASCADE,
    cause_id       text NOT NULL,
    rank           smallint NOT NULL,
    likelihood     text NOT NULL CHECK (likelihood IN ('low', 'medium', 'high')),
    label_en       text NOT NULL,
    source         text NOT NULL CHECK ({SOURCE_CHECK}),
    source_version text NOT NULL,
    PRIMARY KEY (dtc_code, cause_id)
);

CREATE TABLE kg.dtc_component (
    dtc_code     text NOT NULL REFERENCES kg.dtc (code) ON DELETE CASCADE,
    component_id text NOT NULL,
    PRIMARY KEY (dtc_code, component_id)
);
CREATE INDEX dtc_component_component_idx ON kg.dtc_component (component_id);

CREATE TABLE kg.dtc_related (
    dtc_code     text NOT NULL REFERENCES kg.dtc (code) ON DELETE CASCADE,
    related_code text NOT NULL,
    PRIMARY KEY (dtc_code, related_code)
);

-- Free-text symptoms per code. Mapped to the team symptom vocabulary later; kept for retrieval.
CREATE TABLE kg.dtc_symptom_text (
    dtc_code text NOT NULL REFERENCES kg.dtc (code) ON DELETE CASCADE,
    ord      smallint NOT NULL,
    text_en  text NOT NULL,
    PRIMARY KEY (dtc_code, ord)
);

-- Engine layer ------------------------------------------------------------

CREATE TABLE kg.component (
    id     text PRIMARY KEY,
    name   text NOT NULL,
    system text NOT NULL,
    source text NOT NULL CHECK ({SOURCE_CHECK})
);

CREATE TABLE kg.fault (
    id           text PRIMARY KEY,
    name         text NOT NULL,
    system       text NOT NULL,
    component_id text REFERENCES kg.component (id),
    base_prior   double precision NOT NULL CHECK (base_prior > 0 AND base_prior <= 1),
    safety_class text CHECK (safety_class IN ('S0', 'S1', 'S2')),
    source       text NOT NULL CHECK ({SOURCE_CHECK})
);

CREATE TABLE kg.symptom (
    id           text PRIMARY KEY,
    system       text NOT NULL,
    label_en     text NOT NULL,
    label_hi     text,
    icon         text,
    synonyms     text[] NOT NULL DEFAULT '{{}}',
    safety_class text CHECK (safety_class IN ('S0', 'S1', 'S2')),
    source       text NOT NULL CHECK ({SOURCE_CHECK})
);

CREATE TABLE kg.test (
    id           text PRIMARY KEY,
    name         text NOT NULL,
    steps_md     text NOT NULL,
    minutes      integer NOT NULL CHECK (minutes >= 0),
    cost_inr     integer NOT NULL CHECK (cost_inr >= 0),
    tools        text[] NOT NULL DEFAULT '{{}}',
    safety_class text CHECK (safety_class IN ('S0', 'S1', 'S2')),
    source       text NOT NULL CHECK ({SOURCE_CHECK})
);

CREATE TABLE kg.test_outcome (
    test_id text NOT NULL REFERENCES kg.test (id) ON DELETE CASCADE,
    outcome text NOT NULL,
    PRIMARY KEY (test_id, outcome)
);

CREATE TABLE kg.fault_symptom (
    fault_id      text NOT NULL REFERENCES kg.fault (id) ON DELETE CASCADE,
    symptom_id    text NOT NULL REFERENCES kg.symptom (id) ON DELETE CASCADE,
    p_given_fault double precision NOT NULL CHECK (p_given_fault > 0 AND p_given_fault < 1),
    source        text NOT NULL CHECK ({SOURCE_CHECK}),
    PRIMARY KEY (fault_id, symptom_id)
);

-- No FK to kg.dtc on purpose: OBDex reloads must never cascade into curated edges.
CREATE TABLE kg.fault_dtc (
    fault_id       text NOT NULL REFERENCES kg.fault (id) ON DELETE CASCADE,
    dtc_code       text NOT NULL CHECK (dtc_code ~ '^[PBCU][0-3][0-9A-F]{{3}}$'),
    p_given_fault  double precision NOT NULL CHECK (p_given_fault > 0 AND p_given_fault < 1),
    obdex_cause_id text,
    source         text NOT NULL CHECK ({SOURCE_CHECK}),
    PRIMARY KEY (fault_id, dtc_code)
);
CREATE INDEX fault_dtc_dtc_idx ON kg.fault_dtc (dtc_code);

CREATE TABLE kg.test_outcome_prob (
    test_id  text NOT NULL,
    outcome  text NOT NULL,
    fault_id text NOT NULL REFERENCES kg.fault (id) ON DELETE CASCADE,
    p        double precision NOT NULL CHECK (p > 0 AND p < 1),
    source   text NOT NULL CHECK ({SOURCE_CHECK}),
    PRIMARY KEY (test_id, outcome, fault_id),
    FOREIGN KEY (test_id, outcome) REFERENCES kg.test_outcome (test_id, outcome) ON DELETE CASCADE
);

CREATE TABLE kg.fault_prior_adj (
    fault_id    text NOT NULL REFERENCES kg.fault (id) ON DELETE CASCADE,
    make        text NOT NULL,
    model       text NOT NULL DEFAULT '*',
    fuel        text NOT NULL DEFAULT '*',
    multiplier  double precision NOT NULL CHECK (multiplier > 0),
    n_confirmed integer NOT NULL DEFAULT 0,
    PRIMARY KEY (fault_id, make, model, fuel)
);
"""

DOWNGRADE = """
DROP TABLE IF EXISTS kg.fault_prior_adj, kg.test_outcome_prob, kg.fault_dtc, kg.fault_symptom,
    kg.test_outcome, kg.test, kg.symptom, kg.fault, kg.component,
    kg.dtc_symptom_text, kg.dtc_related, kg.dtc_component, kg.dtc_cause, kg.dtc,
    kg.kg_version;
"""


def upgrade() -> None:
    op.execute(UPGRADE)


def downgrade() -> None:
    op.execute(DOWNGRADE)
