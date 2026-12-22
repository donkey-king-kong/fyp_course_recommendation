"""Compare prior-learning factor off and on captures, within each job-market condition and for probes.

Reads a folder holding the four capture conditions plus probes/ and writes one comparison.json.
It reuses the market comparison's loaders and imports the backend factor (run with the project
virtualenv) only to explain each change. It never changes ranking or labels.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from compare_market_factor_runs import (
    changed_slots,
    check_contract,
    check_open_slots,
    compare_metrics,
    counterfactual_result_differences,
    final_score_of,
    invariant,
    key_mismatches,
    load_items,
    load_json,
    pick_signature,
    slots_of,
    summarise_other_captures,
)
from evaluate_recommendation_benchmark import validate_response

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from backend.services.prior_learning_factor import (  # noqa: E402
    APPROVED_COURSE_TAGS,
    get_course_skills,
    get_skill_label,
    load_prior_learning,
)
from backend.services.prerequisite_rules import (  # noqa: E402
    PREREQUISITE_EQUIVALENTS,
    get_reviewed_prerequisite_groups,
)
from backend.services.prior_learning_settings import (  # noqa: E402
    PRIOR_LEARNING_BROAD_SKILLS,
    PRIOR_LEARNING_FACTOR_CAREERS,
)
from backend.services.recommendation_explanations import build_prior_learning_fact  # noqa: E402

MARKET_CONDITIONS = ("off", "on")
ADJUSTMENT_RANGE = (-3, 4)

# Probe captures use the prediction script's format; validate them the same way as other captures.
def load_probes(path: Path) -> dict[tuple[str, str], dict[str, Any]]:
    return {
        ("probe", case["caseId"]): {
            "request": case["request"],
            "response": case["response"],
            "validation": validate_response(case["request"], case["response"]),
        }
        for case in load_json(path)["cases"]
    }

def adjustment_of(rec: dict[str, Any]) -> int:
    return (rec.get("scoreBreakdown") or {}).get("priorLearningAdjustment", 0)

def completed_codes_of(item: dict[str, Any]) -> set[str]:
    return {code.upper() for code in item["request"].get("completedCourseCodes", [])}

# What the factor says about one course for one request, whether or not the course was picked.
def explain_course(item: dict[str, Any], course_code: str) -> dict[str, Any]:
    data = load_prior_learning(item["response"]["careerGoal"], completed_codes_of(item))
    result = data.get_course_result(course_code)
    fact = build_prior_learning_fact(result)
    return {"course": course_code, "adjustment": result.adjustment, "why": fact and fact.text}

# Changed slots, each with the adjustment and reason for both the old and the new course.
def explain_changes(off: dict, on: dict) -> list[dict[str, Any]]:
    changes = []
    for change in changed_slots(off, on):
        item = on[(change["source"], change["key"])]
        row = {name: change[name] for name in ("source", "key", "career", "slot", "courseBefore", "courseAfter", "scoreBefore", "scoreAfter")}
        row["priorBefore"] = change["courseBefore"] and explain_course(item, change["courseBefore"])
        row["priorAfter"] = change["courseAfter"] and explain_course(item, change["courseAfter"])
        changes.append(row)
    return changes

# Per career: slots, changed slots, responses whose course set changed, adjustments and statuses.
def per_career_counts(off: dict, on: dict, changes: list[dict[str, Any]]) -> dict[str, Any]:
    counts: dict[str, Any] = {}
    for key in sorted(off.keys() & on.keys()):
        response = on[key]["response"]
        entry = counts.setdefault(response["careerGoal"], {
            "responses": 0, "totalSlots": 0, "changedSlots": 0, "responsesWithDifferentCourseSet": 0,
            "adjustmentDistribution": Counter(), "factorStatusOn": Counter(), "changedSlotsBySource": Counter(),
        })
        entry["responses"] += 1
        entry["totalSlots"] += len(slots_of(response))
        courses_off = {rec["courseCode"] for rec in off[key]["response"]["recommendations"]}
        courses_on = {rec["courseCode"] for rec in response["recommendations"]}
        entry["responsesWithDifferentCourseSet"] += courses_off != courses_on
        entry["factorStatusOn"][(response.get("priorLearningFactor") or {}).get("status", "missing")] += 1
        for rec in response["recommendations"]:
            entry["adjustmentDistribution"][str(adjustment_of(rec))] += 1
    for change in changes:
        counts[change["career"]]["changedSlots"] += 1
        counts[change["career"]]["changedSlotsBySource"][change["source"]] += 1
    return counts

# Every distinct (career, course, adjustment, reason) among adjusted picks, with how often it occurs.
def adjusted_pick_drivers(on: dict) -> list[dict[str, Any]]:
    drivers: Counter = Counter()
    for item in on.values():
        for rec in item["response"]["recommendations"]:
            if adjustment_of(rec) == 0:
                continue
            why = next((f["text"] for f in rec["explanationFacts"] if f["kind"] == "prior-learning"), None)
            drivers[(item["response"]["careerGoal"], rec["courseCode"], adjustment_of(rec), why)] += 1
    return [
        {"career": career, "course": course, "adjustment": adjustment, "fact": why, "picks": picks}
        for (career, course, adjustment, why), picks in sorted(drivers.items(), key=lambda entry: (entry[0][0], -entry[1], entry[0][1]))
    ]

def check_non_pilot_careers(off: dict, on: dict) -> dict[str, Any]:
    keys = [key for key in sorted(off.keys() & on.keys()) if on[key]["response"]["careerGoal"] not in PRIOR_LEARNING_FACTOR_CAREERS]
    offenders = ["|".join(key) for key in keys if pick_signature(off[key]["response"]) != pick_signature(on[key]["response"])]
    return invariant("non-pilot-careers-identical", "Careers outside the pilot have the same courses, order and scores off and on.", len(keys), offenders)

# A check applied to every pick of the given conditions.
def check_picks(name: str, description: str, conditions: dict, selects, fails) -> dict[str, Any]:
    offenders, checked = [], 0
    for condition, items in conditions.items():
        for key in sorted(items):
            for slot, rec in slots_of(items[key]["response"]).items():
                if not selects(rec):
                    continue
                checked += 1
                if fails(items[key], rec):
                    offenders.append({"condition": condition, "item": "|".join(key), "slot": slot, "course": rec["courseCode"], "adjustment": adjustment_of(rec)})
    return invariant(name, description, checked, offenders)

def check_score_difference(off: dict, on: dict) -> dict[str, Any]:
    offenders, checked = [], 0
    for key in sorted(off.keys() & on.keys()):
        slots_off, slots_on = slots_of(off[key]["response"]), slots_of(on[key]["response"])
        for slot in sorted(slots_off.keys() & slots_on.keys()):
            if slots_off[slot]["courseCode"] != slots_on[slot]["courseCode"]:
                continue
            checked += 1
            difference = final_score_of(slots_on[slot]) - final_score_of(slots_off[slot])
            if difference != adjustment_of(slots_on[slot]):
                offenders.append({"item": "|".join(key), "slot": slot, "course": slots_on[slot]["courseCode"], "scoreDifference": difference, "adjustment": adjustment_of(slots_on[slot])})
    return invariant("score-difference-equals-adjustment", "For unchanged picks, finalScore on minus off equals priorLearningAdjustment.", checked, offenders)

# Picks only show winners, so also run every advanced-tagged course against every captured request.
def check_advanced_never_penalised(on: dict) -> dict[str, Any]:
    offenders, checked = [], 0
    for key in sorted(on):
        item = on[key]
        career = item["response"]["careerGoal"]
        if career not in PRIOR_LEARNING_FACTOR_CAREERS:
            continue
        data = load_prior_learning(career, completed_codes_of(item))
        for course_code in sorted(APPROVED_COURSE_TAGS):
            if "advanced" not in get_course_skills(course_code, data.role_skills).values():
                continue
            checked += 1
            if data.get_course_result(course_code).adjustment < 0:
                offenders.append({"item": "|".join(key), "course": course_code})
    return invariant("advanced-never-penalised", "No course with an advanced role skill is penalised for any captured pilot request.", checked, offenders)

# Every non-zero adjustment over all tagged courses and all captured pilot requests.
def every_candidate_adjustment(on: dict):
    for key in sorted(on):
        item = on[key]
        career = item["response"]["careerGoal"]
        if career not in PRIOR_LEARNING_FACTOR_CAREERS:
            continue
        data = load_prior_learning(career, completed_codes_of(item))
        for course_code in sorted(APPROVED_COURSE_TAGS):
            yield key, course_code, data.get_course_result(course_code)

# Worked out here from the reviewed rules, not with the factor's own helper.
def prerequisite_codes_of(course_code: str) -> set[str]:
    codes = {code for group in get_reviewed_prerequisite_groups(course_code) or () for code in group}
    return codes | {PREREQUISITE_EQUIVALENTS[code] for code in codes if code in PREREQUISITE_EQUIVALENTS}

def check_evidence(on: dict) -> list[dict[str, Any]]:
    broad_labels = {get_skill_label(skill_id) for skill_id in PRIOR_LEARNING_BROAD_SKILLS}
    own_prerequisite, broad_skill, checked = [], [], 0
    for key, course_code, result in every_candidate_adjustment(on):
        checked += 1
        for skill, completed_code in result.skills:
            offender = {"item": "|".join(key), "course": course_code, "skill": skill, "completedCourse": completed_code}
            if completed_code in prerequisite_codes_of(course_code):
                own_prerequisite.append(offender)
            if skill in broad_labels:
                broad_skill.append(offender)
    return [
        invariant("evidence-not-own-prerequisite", "No adjustment names a completed course that is a reviewed prerequisite of the candidate, or its old/new pair.", checked, own_prerequisite),
        invariant("broad-skill-never-used", "No adjustment rests on a broad skill.", checked, broad_skill),
    ]

# Compare prior off with prior on for one set of items.
def compare_pair(off: dict, on: dict, off_eval: dict, on_eval: dict) -> dict[str, Any]:
    changes = explain_changes(off, on)
    conditions = {"prior-off": off, "prior-on": on}
    low, high = ADJUSTMENT_RANGE
    invariants = [
        check_non_pilot_careers(off, on),
        check_picks("off-adjustment-zero", "With the factor off, every priorLearningAdjustment is 0.", {"prior-off": off}, lambda rec: True, lambda item, rec: adjustment_of(rec) != 0),
        check_picks("interest-adjustment-zero", "Interest picks have priorLearningAdjustment 0.", conditions, lambda rec: rec.get("recommendationSource") == "interest", lambda item, rec: adjustment_of(rec) != 0),
        check_open_slots(off, on),
        check_contract(off, on, off_eval, on_eval),
        check_score_difference(off, on),
        check_picks("adjustment-in-range", "Every adjustment lies in [-3, +4].", conditions, lambda rec: True, lambda item, rec: not low <= adjustment_of(rec) <= high),
        check_advanced_never_penalised(on),
        *check_evidence(on),
    ]
    return {
        "responses": {"priorOff": len(off), "priorOn": len(on), "keyMismatches": key_mismatches(off, on)},
        "changedSlotCount": len(changes), "changedSlots": changes,
        "perCareer": per_career_counts(off, on, changes),
        "adjustedPickDrivers": adjusted_pick_drivers(on),
        "invariants": invariants, "allInvariantsPass": all(entry["passed"] for entry in invariants),
    }

def build_comparison(root: Path) -> dict[str, Any]:
    comparison: dict[str, Any] = {"pilotCareers": list(PRIOR_LEARNING_FACTOR_CAREERS)}
    for market in MARKET_CONDITIONS:
        off_folder, on_folder = root / f"market-{market}_prior-off", root / f"market-{market}_prior-on"
        off_eval, on_eval = load_json(off_folder / "benchmark_evaluation.json"), load_json(on_folder / "benchmark_evaluation.json")
        section = compare_pair(load_items(off_folder), load_items(on_folder), off_eval, on_eval)
        section["benchmarkMetrics"] = compare_metrics(off_eval, on_eval)
        section["otherCaptures"] = {
            "priorOff": summarise_other_captures(off_folder), "priorOn": summarise_other_captures(on_folder),
            "counterfactualResultDifferences": counterfactual_result_differences(off_folder, on_folder),
        }
        comparison[f"market-{market}"] = section
        probes_off = load_probes(root / "probes" / f"market-{market}_prior-off.json")
        probes_on = load_probes(root / "probes" / f"market-{market}_prior-on.json")
        comparison[f"probes-market-{market}"] = compare_pair(probes_off, probes_on, {}, {})
    return comparison

def main() -> None:
    parser = argparse.ArgumentParser(description="Compare prior-learning factor off and on captures.")
    parser.add_argument("--root", required=True, help="Folder with the four condition folders and probes/.")
    parser.add_argument("--output", required=True, help="Path of comparison.json to write.")
    args = parser.parse_args()
    comparison = build_comparison(Path(args.root))
    Path(args.output).write_text(json.dumps(comparison, indent=2, sort_keys=True) + "\n")
    for name, section in comparison.items():
        if name == "pilotCareers":
            continue
        print(f"{name}: {section['changedSlotCount']} changed slots; all invariants pass: {section['allInvariantsPass']}")
        for entry in section["invariants"]:
            print(f"  [{'PASS' if entry['passed'] else 'FAIL'}] {entry['name']} (checked {entry['checked']}, offenders {len(entry['offenders'])})")

if __name__ == "__main__":
    main()
