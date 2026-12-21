from pathlib import Path

import pytest

from app.kg.obdex import parse_dir, parse_entry, system_for

ENTRY = {
    "code": "P0301",
    "category": "powertrain",
    "title": {"en": "Cylinder 1 Misfire Detected", "de": "Zylinder 1 Fehlzündung"},
    "description": {"en": "The engine control module counted misfires on cylinder 1."},
    "affected_components": ["ignition_coil", "spark_plug", "ignition_coil"],
    "common_causes": [
        {"id": "compression", "likelihood": "low", "label": {"en": "Low compression"}},
        {"id": "coil", "likelihood": "high", "label": {"en": "Ignition coil faulty"}},
        {"id": "injector", "likelihood": "medium", "label": {"en": "Injector clogged"}},
        {"id": "plug", "likelihood": "high", "label": {"en": "Spark plug worn"}},
    ],
    "symptoms": [{"en": "Engine shakes at idle", "de": "Motor ruckelt"}],
    "repair": {"difficulty": "easy", "diy_possible": True, "estimated_hours": [0.5, 2]},
    "flags": {"mil": True, "limp_mode_possible": False},
    "related_codes": ["P0300", "p0302"],
    "references": ["sae:J2012"],
    "sources": ["x"],
    "reviewed": "2026-11-01",
}


def test_parse_entry_maps_fields_and_ranks_causes() -> None:
    rec = parse_entry(ENTRY)
    assert rec.code == "P0301"
    assert rec.system == "ignition"
    assert rec.title_en == "Cylinder 1 Misfire Detected"
    assert rec.mil is True and rec.limp_mode_possible is False
    assert rec.emissions_relevant is None
    assert (rec.est_hours_min, rec.est_hours_max) == (0.5, 2.0)
    assert str(rec.reviewed) == "2026-11-01"
    # high before medium before low; ties keep OBDex order
    assert [(c.cause_id, c.rank) for c in rec.causes] == [
        ("coil", 1),
        ("plug", 2),
        ("injector", 3),
        ("compression", 4),
    ]
    assert rec.components == ("ignition_coil", "spark_plug")
    assert rec.related == ("P0300", "P0302")
    assert rec.symptoms_en == ("Engine shakes at idle",)


def test_parse_entry_tolerates_missing_optional_fields() -> None:
    rec = parse_entry(
        {"code": "u0100", "category": "network", "title": {"en": "Lost Comm With ECM"}}
    )
    assert rec.code == "U0100"
    assert rec.system == "network"
    assert rec.causes == () and rec.description_en is None


@pytest.mark.parametrize(
    ("code", "category", "system"),
    [
        ("P0171", "powertrain", "fuel_air"),
        ("P0420", "powertrain", "emissions"),
        ("P0700", "powertrain", "transmission"),
        ("P0A80", "powertrain", "hybrid"),
        ("P2187", "powertrain", "powertrain"),
        ("C0035", "chassis", "chassis"),
    ],
)
def test_system_for(code: str, category: str, system: str) -> None:
    assert system_for(code, category) == system


def test_parse_dir_rejects_duplicates(tmp_path: Path) -> None:
    (tmp_path / "a.yaml").write_text(
        "- code: P0001\n  category: powertrain\n  title: {en: Fuel Volume Regulator}\n"
    )
    (tmp_path / "b.yaml").write_text(
        "- code: P0001\n  category: powertrain\n  title: {en: Fuel Volume Regulator}\n"
    )
    with pytest.raises(ValueError, match="duplicate DTC P0001"):
        parse_dir(tmp_path)
