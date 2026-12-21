"""Compare static (job-market factor off) and market-informed (factor on) recommendation captures.

Reads two capture folders written by the existing evaluation scripts and writes one comparison.json.
Standard library only. It measures what the factor changes; it never changes ranking or labels.
"""
import argparse
import ast
import json
import re
from pathlib import Path
from typing import Any, Optional

DEFAULT_SETTINGS_PATH = "backend/services/job_market_settings.py"
EXCLUDED_PREFIX_PATTERN = re.compile(r"^(CE|CPE|CSC|CZ)\d")
METRIC_CASE_FIELDS = ("rankedCourseOrder", "precisionAtK", "ndcgAtK", "precisionAtReturned", "ndcgAtReturned")
SOURCES = ("benchmark", "grid", "positioned", "counterfactual")

# Read one JSON file.
def load_json(path: Path) -> Any:
    with path.open() as file:
        return json.load(file)

# Read JOB_MARKET_FACTOR_CAREERS from the settings file without importing the backend.
def read_factor_careers(settings_path: Path) -> list[str]:
    tree = ast.parse(settings_path.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "JOB_MARKET_FACTOR_CAREERS" for t in node.targets):
            return list(ast.literal_eval(node.value))
    raise SystemExit(f"JOB_MARKET_FACTOR_CAREERS not found in {settings_path}")

# Flatten the five capture files of one folder into response items keyed by (source, key).
def load_items(folder: Path) -> dict[tuple[str, str], dict[str, Any]]:
    items: dict[tuple[str, str], dict[str, Any]] = {}
    for case in load_json(folder / "benchmark_responses.json")["cases"]:
        items[("benchmark", case["caseId"])] = {"request": case["request"], "response": case["response"], "validation": None}
    for cell in load_json(folder / "coverage_grid.json")["cells"]:
        key = "/".join((cell["career"], cell["slotConfig"], cell["progressStage"], cell["preferenceMode"]))
        items[("grid", key)] = {"request": cell["request"], "response": cell["response"], "validation": cell["supplementaryValidation"], "invariantViolations": cell["invariantViolations"]}
    for scenario in load_json(folder / "positioned_scenarios.json")["scenarios"]:
        items[("positioned", scenario["name"])] = {"request": scenario["request"], "response": scenario["response"], "validation": scenario["supplementaryValidation"]}
    for index, capture in enumerate(load_json(folder / "counterfactual.json")["captures"]):
        items[("counterfactual", f"{capture['caseId']}#{index}")] = {"request": capture["request"], "response": capture["response"], "validation": capture["supplementaryValidation"]}
    return items

# Map slot id to recommendation for one response.
def slots_of(response: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {rec["matchedChoiceSlotId"]: rec for rec in response.get("recommendations", [])}

# Market bonus of a recommendation (0 when the field is missing, as in older captures).
def bonus_of(rec: Optional[dict[str, Any]]) -> Optional[int]:
    if rec is None:
        return None
    return (rec.get("scoreBreakdown") or {}).get("marketBonus", 0)

# Final score of a recommendation.
def final_score_of(rec: dict[str, Any]) -> Any:
    return (rec.get("scoreBreakdown") or {}).get("finalScore", rec.get("score"))

# Career goal of a response item.
def career_of(item: dict[str, Any]) -> str:
    return item["response"]["careerGoal"]

# List every slot whose course differs between two sets of items, with bonus and market detail.
def changed_slots(before: dict, after: dict) -> list[dict[str, Any]]:
    changes = []
    for key in sorted(before.keys() & after.keys()):
        slots_before, slots_after = slots_of(before[key]["response"]), slots_of(after[key]["response"])
        for slot in sorted(slots_before.keys() | slots_after.keys()):
            rec_before, rec_after = slots_before.get(slot), slots_after.get(slot)
            course_before = rec_before["courseCode"] if rec_before else None
            course_after = rec_after["courseCode"] if rec_after else None
            if course_before == course_after:
                continue
            detail = (rec_after or {}).get("marketDetail") or {}
            changes.append({
                "source": key[0], "key": key[1], "career": career_of(after[key]), "slot": slot,
                "courseBefore": course_before, "courseAfter": course_after,
                "marketBonusBefore": bonus_of(rec_before), "marketBonusAfter": bonus_of(rec_after),
                "scoreBefore": rec_before and final_score_of(rec_before), "scoreAfter": rec_after and final_score_of(rec_after),
                "marketSkill": detail.get("skillLabel"), "marketSkillPostings": detail.get("skillPostings"), "marketPostings": detail.get("postings"),
            })
    return changes

# Report items that exist in only one of the two folders.
def key_mismatches(off: dict, on: dict) -> dict[str, list[str]]:
    return {"onlyInOff": sorted("|".join(k) for k in off.keys() - on.keys()), "onlyInOn": sorted("|".join(k) for k in on.keys() - off.keys())}

# Count slots, changes, bonuses and factor statuses per career.
def per_career_counts(off: dict, on: dict, changes: list[dict[str, Any]]) -> dict[str, Any]:
    counts: dict[str, Any] = {}
    for key in sorted(off.keys() & on.keys()):
        career = career_of(on[key])
        entry = counts.setdefault(career, {
            "totalSlots": 0, "changedSlots": 0, "slotsWithBonus": 0, "bonusDistribution": {str(n): 0 for n in range(6)},
            "marketFactorStatusOff": {}, "marketFactorStatusOn": {}, "bySource": {},
        })
        slots_on = slots_of(on[key]["response"])
        source_entry = entry["bySource"].setdefault(key[0], {"responses": 0, "totalSlots": 0, "changedSlots": 0})
        entry["totalSlots"] += len(slots_on)
        source_entry["responses"] += 1
        source_entry["totalSlots"] += len(slots_on)
        for rec in slots_on.values():
            bonus = bonus_of(rec)
            entry["bonusDistribution"][str(bonus)] = entry["bonusDistribution"].get(str(bonus), 0) + 1
            entry["slotsWithBonus"] += 1 if bonus >= 1 else 0
        for condition, items in (("marketFactorStatusOff", off), ("marketFactorStatusOn", on)):
            status = (items[key]["response"].get("marketFactor") or {}).get("status", "missing")
            entry[condition][status] = entry[condition].get(status, 0) + 1
    for change in changes:
        counts[change["career"]]["changedSlots"] += 1
        counts[change["career"]]["bySource"][change["source"]]["changedSlots"] += 1
    for entry in counts.values():
        entry["shareWithBonus"] = round(entry["slotsWithBonus"] / entry["totalSlots"], 4) if entry["totalSlots"] else 0
    return counts

# Build one invariant result.
def invariant(name: str, description: str, checked: int, offenders: list[Any]) -> dict[str, Any]:
    return {"name": name, "description": description, "passed": not offenders, "checked": checked, "offenders": offenders}

# Courses, order and scores of a response's recommendations.
def pick_signature(response: dict[str, Any]) -> list[list[Any]]:
    return [[rec["courseCode"], rec["score"]] for rec in response.get("recommendations", [])]

# Careers outside the factor list must give identical picks off and on.
def check_non_factor_careers(off: dict, on: dict, factor_careers: list[str]) -> dict[str, Any]:
    offenders, checked = [], 0
    for key in sorted(off.keys() & on.keys()):
        if career_of(on[key]) in factor_careers:
            continue
        checked += 1
        if pick_signature(off[key]["response"]) != pick_signature(on[key]["response"]):
            offenders.append({"item": "|".join(key), "career": career_of(on[key])})
    return invariant("non-factor-careers-identical", "Careers outside JOB_MARKET_FACTOR_CAREERS have the same courses, order and scores off and on.", checked, offenders)

# With the factor off, every pick has marketBonus 0.
def check_off_bonus_zero(off: dict) -> dict[str, Any]:
    offenders, checked = [], 0
    for key in sorted(off):
        for slot, rec in slots_of(off[key]["response"]).items():
            checked += 1
            if bonus_of(rec) != 0:
                offenders.append({"item": "|".join(key), "slot": slot, "marketBonus": bonus_of(rec)})
    return invariant("off-bonus-zero", "With the factor off, every marketBonus is 0.", checked, offenders)

# Interest picks never get a market bonus, in either condition.
def check_interest_bonus_zero(off: dict, on: dict) -> dict[str, Any]:
    offenders, checked = [], 0
    for condition, items in (("off", off), ("on", on)):
        for key in sorted(items):
            for slot, rec in slots_of(items[key]["response"]).items():
                if rec.get("recommendationSource") == "interest":
                    checked += 1
                    if bonus_of(rec) != 0:
                        offenders.append({"condition": condition, "item": "|".join(key), "slot": slot, "marketBonus": bonus_of(rec)})
    return invariant("interest-bonus-zero", "Interest picks have marketBonus 0 in both conditions.", checked, offenders)

# Open slots (course code and reason) must be the same off and on.
def check_open_slots(off: dict, on: dict) -> dict[str, Any]:
    offenders, checked = [], 0
    for key in sorted(off.keys() & on.keys()):
        checked += 1
        open_off = sorted((s["courseCode"], s["reason"]) for s in off[key]["response"].get("openChoiceSlots", []))
        open_on = sorted((s["courseCode"], s["reason"]) for s in on[key]["response"].get("openChoiceSlots", []))
        if open_off != open_on:
            offenders.append({"item": "|".join(key), "career": career_of(on[key]), "off": open_off, "on": open_on})
    return invariant("open-slots-unchanged", "The factor never adds or removes an open slot (count and reason).", checked, offenders)

# Cheap direct checks for completed, fixed and excluded-prefix picks.
def direct_pick_problems(item: dict[str, Any]) -> list[str]:
    blocked = {c.upper() for c in item["request"].get("completedCourseCodes", []) + item["request"].get("excludedCourseCodes", [])}
    problems = []
    for rec in item["response"].get("recommendations", []):
        code = rec["courseCode"].upper()
        if code in blocked:
            problems.append(f"{rec['courseCode']} is completed or fixed")
        if EXCLUDED_PREFIX_PATTERN.match(code):
            problems.append(f"{rec['courseCode']} has an excluded prefix")
    return problems

# Reuse the scripts' own contract violations and add the direct completed/prefix check, per condition.
def check_contract(off: dict, on: dict, off_eval: dict, on_eval: dict) -> dict[str, Any]:
    offenders, checked = [], 0
    for condition, items, evaluation in (("off", off, off_eval), ("on", on, on_eval)):
        for key in sorted(items):
            checked += 1
            item = items[key]
            problems = list((item["validation"] or {}).get("violations", [])) + list(item.get("invariantViolations", [])) + direct_pick_problems(item)
            if problems:
                offenders.append({"condition": condition, "item": "|".join(key), "problems": problems})
        if evaluation.get("supplementaryViolationCount"):
            offenders.append({"condition": condition, "item": "benchmark_evaluation", "problems": [f"supplementaryViolationCount={evaluation['supplementaryViolationCount']}"]})
    return invariant("contract-and-exclusions", "No pick is completed/fixed, has a CE/CPE/CSC/CZ prefix, or breaks the response contract (slot fit, uniqueness, score consistency), using the scripts' supplementaryValidation.", checked, offenders)

# For the same pick off and on, finalScore on minus off equals marketBonus.
def check_score_difference(off: dict, on: dict) -> dict[str, Any]:
    offenders, checked = [], 0
    for key in sorted(off.keys() & on.keys()):
        slots_off, slots_on = slots_of(off[key]["response"]), slots_of(on[key]["response"])
        for slot in sorted(slots_off.keys() & slots_on.keys()):
            if slots_off[slot]["courseCode"] != slots_on[slot]["courseCode"]:
                continue
            checked += 1
            difference = final_score_of(slots_on[slot]) - final_score_of(slots_off[slot])
            if difference != bonus_of(slots_on[slot]):
                offenders.append({"item": "|".join(key), "slot": slot, "course": slots_on[slot]["courseCode"], "scoreDifference": difference, "marketBonus": bonus_of(slots_on[slot])})
    return invariant("score-difference-equals-bonus", "For unchanged picks, finalScore on minus off equals marketBonus.", checked, offenders)

# Benchmark metrics side by side, plus the cases whose ranking or metrics differ.
def compare_metrics(off_eval: dict, on_eval: dict) -> dict[str, Any]:
    names = [name for name, value in off_eval.items() if isinstance(value, (int, float)) and not isinstance(value, bool)]
    metrics = {name: {"off": off_eval[name], "on": on_eval.get(name), "difference": round(on_eval.get(name, 0) - off_eval[name], 6)} for name in names}
    on_cases = {case["caseId"]: case for case in on_eval["cases"]}
    differing = []
    for case in off_eval["cases"]:
        other = on_cases.get(case["caseId"], {})
        if any(case.get(field) != other.get(field) for field in METRIC_CASE_FIELDS):
            differing.append({"caseId": case["caseId"], "off": {f: case.get(f) for f in METRIC_CASE_FIELDS}, "on": {f: other.get(f) for f in METRIC_CASE_FIELDS}})
    return {"scope": "Draft benchmark labels; not an optimisation target.", "metrics": metrics, "casesWithDifferentRankOrMetrics": differing}

# Summarise the grid, positioned and counterfactual captures of one folder.
def summarise_other_captures(folder: Path) -> dict[str, Any]:
    grid, positioned, counterfactual = (load_json(folder / name) for name in ("coverage_grid.json", "positioned_scenarios.json", "counterfactual.json"))
    statuses: dict[str, int] = {}
    for scenario in positioned["scenarios"]:
        statuses[scenario["observation"]["status"]] = statuses.get(scenario["observation"]["status"], 0) + 1
    return {
        "gridCells": grid["totalCells"], "gridEmptySlots": sum(len(c["emptySlots"]) for c in grid["cells"]),
        "gridWeakFitCells": sum(1 for c in grid["cells"] if c["weakFitPicks"]), "gridSupplementaryViolations": grid["supplementaryViolationCount"],
        "positionedScenarios": len(positioned["scenarios"]), "positionedStatuses": statuses,
        "counterfactualChecks": counterfactual["totalChecks"], "counterfactualPassed": counterfactual["passed"],
        "counterfactualFailed": counterfactual["failed"], "counterfactualInconclusive": counterfactual["inconclusive"],
        "counterfactualSupplementaryViolations": counterfactual["supplementaryViolationCount"],
    }

# Compare saved results of the same named checks (passed / inconclusive) between two folders.
def counterfactual_result_differences(off_folder: Path, on_folder: Path) -> list[dict[str, Any]]:
    on_results = {r["name"]: r for r in load_json(on_folder / "counterfactual.json")["results"]}
    differences = []
    for result in load_json(off_folder / "counterfactual.json")["results"]:
        other = on_results.get(result["name"])
        if other is None or (result["passed"], result["inconclusive"]) != (other["passed"], other["inconclusive"]):
            differences.append({"name": result["name"], "off": [result["passed"], result["inconclusive"]], "on": other and [other["passed"], other["inconclusive"]]})
    return differences

# Count the slots that differ between off and the historical baseline, with the differing items listed.
def compare_to_baseline(off: dict, baseline: dict) -> dict[str, Any]:
    changes = changed_slots(baseline, off)
    by_source = {source: sum(1 for c in changes if c["source"] == source) for source in SOURCES}
    return {
        "note": "For information only. Later reviewed changes (for example the Cloud tag correction) explain differences; this is not a failure.",
        "differingSlots": len(changes), "differingSlotsBySource": by_source,
        "differingItems": sorted({f"{c['source']}|{c['key']}" for c in changes}),
        "slots": [{k: c[k] for k in ("source", "key", "career", "slot", "courseBefore", "courseAfter")} for c in changes],
        "keyMismatches": key_mismatches(baseline, off),
    }

# Build the whole comparison.
def build_comparison(off_folder: Path, on_folder: Path, baseline_folder: Optional[Path], settings_path: Path) -> dict[str, Any]:
    off, on = load_items(off_folder), load_items(on_folder)
    factor_careers = read_factor_careers(settings_path)
    off_eval, on_eval = load_json(off_folder / "benchmark_evaluation.json"), load_json(on_folder / "benchmark_evaluation.json")
    changes = changed_slots(off, on)
    invariants = [
        check_non_factor_careers(off, on, factor_careers), check_off_bonus_zero(off), check_interest_bonus_zero(off, on),
        check_open_slots(off, on), check_contract(off, on, off_eval, on_eval), check_score_difference(off, on),
    ]
    comparison = {
        "factorCareers": factor_careers,
        "responses": {"off": len(off), "on": len(on), "compared": len(off.keys() & on.keys()), "keyMismatches": key_mismatches(off, on)},
        "changedSlotCount": len(changes), "changedSlots": changes,
        "perCareer": per_career_counts(off, on, changes),
        "invariants": invariants, "allInvariantsPass": all(i["passed"] for i in invariants),
        "benchmarkMetrics": compare_metrics(off_eval, on_eval),
        "otherCaptures": {"off": summarise_other_captures(off_folder), "on": summarise_other_captures(on_folder), "counterfactualResultDifferences": counterfactual_result_differences(off_folder, on_folder)},
    }
    if baseline_folder:
        comparison["offVersusBaseline"] = compare_to_baseline(off, load_items(baseline_folder))
    return comparison

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare factor-off and factor-on recommendation captures.")
    parser.add_argument("--off", required=True, help="Folder with the factor-off captures.")
    parser.add_argument("--on", required=True, help="Folder with the factor-on captures.")
    parser.add_argument("--baseline", help="Optional historical folder to compare the off captures against (information only).")
    parser.add_argument("--settings", default=DEFAULT_SETTINGS_PATH, help="Path to job_market_settings.py (read, not imported).")
    parser.add_argument("--output", required=True, help="Path of comparison.json to write.")
    return parser.parse_args()

def main() -> None:
    args = parse_args()
    comparison = build_comparison(Path(args.off), Path(args.on), Path(args.baseline) if args.baseline else None, Path(args.settings))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(comparison, indent=2, sort_keys=True) + "\n")
    print(f"Wrote {output}: {comparison['changedSlotCount']} changed slots; all invariants pass: {comparison['allInvariantsPass']}")
    for item in comparison["invariants"]:
        print(f"  [{'PASS' if item['passed'] else 'FAIL'}] {item['name']} (checked {item['checked']}, offenders {len(item['offenders'])})")

if __name__ == "__main__":
    main()
