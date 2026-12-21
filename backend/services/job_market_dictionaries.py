from pathlib import Path

# The one place that says which skill dictionary belongs to which career.
# The loader reads it to count skills; the factor reads it to label them.
SKILL_DICTIONARIES = {
    "software-engineer": Path(__file__).resolve().parents[2] / "data" / "skills" / "swe_skill_taxonomy.json",
    "data-engineer": Path(__file__).resolve().parents[2] / "data" / "skills" / "data_engineer_skill_taxonomy.json",
}
