# Market Factor Design Review (Step 5)

Date: 2026-12-04. Independent design review, no code changed. Scripts and raw outputs are in `/tmp/market_factor_review/` (not committed). Every number below comes from one of: the live local database (`job_market_runs`, `job_market_skill_demand`, read-only), `data/course_skill_tags.json` (approved tags only), `data/skills/swe_skill_taxonomy.json`, `backend/services/recommendation_service.py`, or an in-process re-run of the 24 frozen benchmark requests from `data/review/baseline_2026-11-03/benchmark_responses.json` (read-only; it reproduced 24 cases / 53 recommendations). Nothing was tuned to benchmark labels or metrics.

## 1. Recommendation summary

- **Cap:** at most **5 points** added to a candidate's score (half of the existing 10-point "near-tie" window `DIVERSITY_RELEVANCE_TIE_THRESHOLD`, and below every named structural bonus except unlock and current-semester).
- **Formula:** `bonus = round(5 × course_market)`. `course_market` = the highest *demand* among the course's approved skill families. `demand = min(1, share / 0.30)`, where `share` = posting count ÷ posting total at the selected seniority levels. No depth weight, no summing across tags.
- **Overlap:** `sql` and `sql-databases` count as one family (take the max).
- **Recency:** pool up to the latest 3 successful runs (started within 120 days, same dictionary version) by summing counts and totals. One run is fine.
- **Minimum evidence:** at least **50** pooled postings at the selected levels, and at least **5** postings mentioning a skill before it counts. Below that the bonus is 0 and the response records why.
- **Placement:** added **after** the `has_strong_career_evidence` check and the `MIN_ASSIGNED_RECOMMENDATION_SCORE` check, and not used for `recommendationConfidence`. So the factor cannot create strong career evidence or push a course over the threshold. I agree with the constraint and this is how to enforce it.
- **Scope:** career picks (pass 1) only. Interest picks (pass 2) get no market bonus.
- **Switch:** backend setting, **default OFF** at merge so output is identical to today. Turn ON only after the Step 6 "safe to enable" checks (section 6). Remove the switch once decided.
- **Careers:** only careers that have a successful run (Software Engineer today) are affected.
- **Caveat the owner should know:** the planned Python-vs-C++ counterfactual cannot show a real ranking change (section 3.3).

## 2. Current score scale

Source: in-process re-run of the 24 benchmark requests (six careers, 53 recommendations, all `career` source, no interest picks).

| Quantity | Result |
| --- | --- |
| `finalScore` of picks | min 19, p25 43, median 59, p75 67, max 85 |
| `finalScore` of all candidates that survive the gates (721 slot entries) | min 13, p25 23, median 31, p75 43, p90 58 |
| `careerSkillScore` (picks) | mean 15.6, range 5-27 |
| `preferenceBoost` | mean 18.6, range 0-42 (first match alone is 21) |
| `sameFacultyBoost` | always 8 |
| `mpeSpecialisationBoost` | 12 when present (20 of 53 picks) |
| `defaultProfileAdjustment` | -16 to +14 (9 of 53 picks) |
| `currentSemesterBonus` | 3 when present; `unlockContribution` and planning penalty were 0 for every pick |
| Gap between best and second-best candidate in a slot (50 slot pools with 2+ candidates) | p10 2, p25 3, **median 7**, p75 17, max 39 |
| Share of slot pools with gap ≤3 / ≤5 / ≤10 | 28% / 36% / 56% |
| Candidates within 10 points of the slot's best | median 2, max 5 |
| Candidates scoring below 15 | 1.5% (the threshold of 10 rarely binds) |

Limits: the pools count the same course once per slot it fits, and only SE cases are affected by the factor (13 cases, 31 picks).

What this implies:

- A bonus of 5 is about 8% of a median pick, one third of the average career-skill score, and less than half of one preference match. It can decide a contest only when the gap is ≤5 (about a third of slots), and it can overturn only the weakest leads.
- The codebase already defines "similarly relevant" as within 10 points. A cap at or above 10 would let market data overturn what the project already treats as a real relevance difference. Market data is the noisiest input (section 3.1), so it should sit below that line.

## 3. Market data and simulation

### 3.1 Entry-level demand (run 1, Indeed Singapore, 2026-12-04)

Only one successful run exists: 227 postings, of which **80 entry**, 32 mid, 53 senior, 62 unknown. The setting `("entry",)` therefore uses 80 postings and ignores the 62 unknown (27%).

Shares for skills that have approved tags (all 20 are below 0.36), with a 95% Wilson interval for a few:

| Skill | Entry postings | Share | 95% interval |
| --- | --- | --- | --- |
| python | 28 | 0.350 | 0.26-0.46 |
| cloud-general, linux | 21 each | 0.263 | 0.18-0.37 |
| sql | 18 | 0.225 | 0.15-0.33 |
| networking | 15 | 0.188 | 0.12-0.29 |
| c-cpp | 12 | 0.150 | 0.09-0.24 |
| object-oriented, security-basics | 9 each | 0.113 | |
| etl-pipelines | 8 | 0.100 | |
| llm-genai, sql-databases | 7 each | 0.088 | |
| data-structures-algorithms | 5 | 0.062 | |
| machine-learning | 5 | 0.062 | 0.03-0.14 |
| sdlc | 4 | 0.050 | |
| distributed-systems | 3 | 0.037 | 0.01-0.11 |
| concurrency, data-modelling, encryption, nosql, performance | 2 each | 0.025 | |

What this shows:

- Differences such as 0.19 vs 0.15 are inside the sampling noise. The factor can only be a weak tie-breaker.
- The most generic skills (debugging 0.43, Git 0.30, CI/CD 0.25, AWS 0.23, Docker 0.20, Agile 0.19) have **no approved tag**, so they cannot dominate today. No tagged skill is near-universal.
- Seniority matters: networking is 0.19 for entry but 0.04 for senior; cloud is 0.26 entry but 0.06 mid; Python is 0.35 entry and 0.44 mid. Mixing levels would change the picture.
- `sql` and `sql-databases`: in the 80 entry postings, 18 mention `sql`, 7 mention `sql-databases`, 6 mention both, 19 mention either. The database stores only per-skill counts, so the true union cannot be recovered at read time; the max (18) is a close lower bound.

### 3.2 Candidate formulas (market score per course, before the cap)

Share-based values, 39 courses with approved tags. "Sat." means `min(1, share/0.30)` with the minimum-5 rule, which is the recommended input.

| Formula | Range | Top courses (value) | Behaviour |
| --- | --- | --- | --- |
| Plain sum of shares | 0.025-0.363 | SC2207 (.363), SC1015 (.35), SC3021 (.35), SC4052 (.30), SC3103 (.29) | Rewards how many tags a course has. SC2207 wins only because it has 4 tags, including the overlapping `sql` and `sql-databases`. |
| Mean of shares | 0.025-0.350 | SC1015, SC3021 (.35), SC2008, SC3030, SC4030, SC4031 (.19) | Punishes courses with several tags (SC3103 falls from .29 to .14, SC2207 to .09). |
| Max of shares | 0.025-0.350 | SC1015, SC3021 (.35), SC3103, SC4052 (.26), SC2207 (.23) | Ignores how many tags were drafted. |
| Overlap-merged sum | 0.025-0.350 | SC1015, SC3021 (.35), SC4052 (.30), SC3103 (.29), SC2207 (.28) | Better than the plain sum but still tag-count sensitive. |
| Max with depth weight (intro 0.5, advanced 1.0) | 0.019-0.263 | SC3103 (.26), SC3030 (.19), SC4063 (.19), SC1015 and SC3021 (.18) | Halves every introductory course, which is the wrong direction for entry-level demand (section 4). |

Recommended final values with cap 5 (`max`, overlap-merged, saturated at 0.30, minimum-5):

| Bonus | Courses (approved-tag skill that sets it) |
| --- | --- |
| 5 | SC1015, SC3021 (python) |
| 4 | SC4052 (cloud-general), SC3103 (linux), SC2207 (sql) |
| 3 | SC2008, SC3030, SC4030, SC4031, SC4063 (networking), SC1008 (c-cpp, 2.5 rounds up) |
| 2 | SC2002, SC2302 (object-oriented), SC4012, SC4013 (security-basics), SC4025 (etl-pipelines) |
| 1 | SC3020 (sql-databases), SC4062 (llm-genai), ML courses at exactly 5 postings, data-structures courses at exactly 5 postings |
| 0 | SC2006, SC3040 (sdlc, 4 postings), SC4023, SC4051, SC4053 (distributed-systems, 3), SC4010, SC4017, SC4050, SC4064 and all untagged courses |

Note that 7 courses lose all bonus purely because the evidence is thin. That is a finding about SE entry postings (distributed systems is asked in 3 of 80), not a defect.

### 3.3 Effect on the real assignment (13 SE cases, 31 slot assignments)

The simulation added the bonus to each surviving candidate and ran the real slot-assignment code (including diversity).

| Cap | Formula "max" | Formula "sum" | Max with depth weight |
| --- | --- | --- | --- |
| 3 | 2 of 31 changed | 2 | 0 |
| **5** | **2 of 31 changed** | 2 | 1 |
| 8 | 4 | 4 | 1 |
| 10 | 10 | 10 | 1 |
| 15 | 12 | 12 | 8 |

I did not pick the cap from this table. It was derived from the score scale (section 2) first. The table is reported to show a sharp jump between 8 and 10, consistent with the tie-window argument. At cap 5 the two changed assignments swap one tagged course for another (SC4012→SC4063 and SC4050→SC4052). At cap 8 an untagged course (SC4022) starts being displaced by a tagged one, which is the thin-evidence bias discussed in section 7. I have **not** judged whether any change is an improvement; that needs course-content review in Step 6.

Eligibility check: in every simulated scenario the set of filled slots was identical to the baseline.

Candidate-pool coverage: of the 39 tagged courses, 21 appear in at least one benchmark candidate pool; 18 never do (SC1003, SC1007, SC1008, SC1015, SC1303, SC1315, SC2001, SC2002, SC2006, SC2008, SC2207, SC2300, SC2301, SC2302, SC3103, SC4025, SC4040, SC4172). In 11 of the 31 SE slots a tagged and an untagged candidate were within 10 points of the best, so the asymmetry can matter.

**Counterfactual feasibility.** The only approved `c-cpp` tag is on SC1008, and the only `python` tags are on SC1015 and SC3021. SC1008 and SC1015 never appear in a candidate pool; SC3021 does, but competes with nothing that a C++ run would lift. Simulated "Python-heavy" and "C++-heavy" runs (cap 5) produce **identical** assignments (0 differences). A "networking-heavy" versus "ML-heavy" pair produced 3 changed assignments (SC4063↔SC4052 and SC4001↔SC4052) with identical slot sets. Section 6 uses that pair for the slot-level test and keeps Python vs C++ as a formula-level test.

## 4. Design details

**Cap.** 5 points, a fixed constant derived from the scale, then evaluated, not searched. Reasons: half the 10-point near-tie window; about a third of the median top-two gap of 7 (so it decides roughly a third of contests at most); smaller than `SAME_FACULTY_BOOST` (8), `MPE_SPECIALISATION_CAREER_BOOST` (12), and the first preference match (21); the market data are the least certain signal (intervals of about ±0.1 at n=80, tags drafted from catalog text).

**Formula (plain words).** For each approved tag, find how many of the pooled entry-level postings mention that skill. Divide by the total to get a share. Treat any share of 30% or more as "fully in demand" (value 1) and scale smaller shares linearly. A course scores as high as the most in-demand skill family it teaches. Multiply by 5 and round.

```text
pool   = latest up to 3 success runs started within 120 days, same skill_dictionary_version
N      = sum of entry_postings over pool          # levels from JOB_MARKET_SENIORITY_LEVELS
if not enabled or N < 50: bonus = 0, reason recorded
for each approved tag t of the course:
    c = sum posting_count(skill=t.skillId, levels) over pool
    if c < 5: d[t] = 0
    else:     d[t] = min(1.0, (c / N) / 0.30)
family(sql, sql-databases) -> use max of members
course_market = max over families of d, or 0 if no approved tag
bonus = round_positive_score(5 * course_market)    # integer 0..5
final_score = base_score + bonus                   # added after the gates
```

**Normalisation.** Fixed reference share (0.30), saturating at 1. A per-career min-max rescale (best skill always 1) was rejected because it hides absolute demand and would give a full bonus even if every skill were rare. The 0.30 value is a documented judgement ("about one posting in three"), close to the top tagged skill (Python at 0.35), not tuned. Sensitivity is low because the cap bounds the effect.

**Generic and near-universal skills.** Today none of the tagged skills is generic (all ≤0.35). The saturation at 0.30 is also the guard: a skill in 90% of postings gets the same value as one in 30%, so no skill can dominate. If Git, debugging or CI/CD later gain approved tags, treat them the same way and show their effect in the evaluation. Do not apply IDF or catalog-frequency weighting (section 5).

**Overlap.** Take the max inside a family (`sql` + `sql-databases`) and the max across families for the course, so tag count does not matter. The family list is a small hand-written table of dictionary skills that overlap (start with the SQL pair); extend it when new tags are approved. Posting-level union cannot be computed from stored counts.

**Depth.** Do not weight by depth now. The entry-level market asks for working knowledge, which introductory courses supply; weighting would favour advanced courses and halves intro Python courses (section 3.2). Depth judgments are also labelled provisional, and one was already changed in review (SC4025). Depth becomes relevant if mid or senior levels are added to `JOB_MARKET_SENIORITY_LEVELS`: then weight advanced tags by mid and senior demand. Keep depth stored, and use it only in the explanation.

**Recency.** Sum counts and totals over up to the 3 latest successful runs started within 120 days with the same dictionary version, then compute the share (this weights larger runs correctly, unlike averaging shares). With one run, use it (as today). With 2, pool 2. A run older than 120 days is dropped; if none remain, the factor is off with reason `stale`. Run IDs used are returned.

**Minimum evidence.** N ≥ 50 pooled postings at the selected levels (the current 80 passes; below 50 a single posting moves a share by 2+ points and intervals exceed ±0.13), and ≥5 postings per skill. Below the evidence minimum the bonus is exactly 0 and the response says `market-factor-off: insufficient-postings`, `stale`, `no-run`, or `disabled`. The values 50, 5, 120 are judgement values, to be reported, not tuned.

**Two-pass assignment.** Career picks only. Pass 2 interest picks have no career evidence by design ("Not directly tied to your career goal"), so a market bonus would imply career relevance that was not established. In pass 1 the bonus is added to the score used for ordering and the diversity tie window, so it can reorder only inside a 5-point margin of the ordinary comparison.

**Explanation.** When bonus ≥1, the backend may return a separate field (not a score breakdown), for example: "Market evidence: this module's catalog text teaches Python, asked for in 35% of 80 entry-level Software Engineer postings (Indeed Singapore, run 1)." It must not say "strong match" or "in demand" without the share, and not appear when the bonus is 0.

**Enforcing "never create strong evidence".** In `recommend_courses`, keep `adjusted_score` as the gating score, compute `final = adjusted_score + market_bonus` after the gating, pass `adjusted_score` to `get_recommendation_confidence`, and store `marketBonus` separately in the breakdown (hidden in the UI).

## 5. Alternatives considered

| Alternative | Why not |
| --- | --- |
| Plain sum of shares | Rewards the number of drafted tags; SC2207 tops the list through an overlapping pair. |
| Mean of shares | Penalises courses that teach one popular and one rare skill. |
| Min-max normalisation per career | Always gives some course a full bonus; hides low absolute demand; hard to explain. |
| IDF / catalog-frequency weighting | IDF fits document discrimination. Here it would down-weight skills many courses teach (machine learning, 8 tags), which reflects catalog supply, not student need. Not cited because I did not verify a source for this use. |
| Depth weighting | See section 4; wrong direction for entry-level demand. |
| Multiplicative factor (`score × (1 + m)`) | Amplifies already strong picks and makes the effective cap depend on the base score. |
| Larger cap (8-15) | Displaces untagged courses and, from 10, overrides the project's own near-tie window. |
| Applying to interest picks | Would imply career relevance for non-career picks. |
| Averaging shares across runs | Gives a small run the same weight as a large one. |
| LLM or embedding similarity | Excluded by the project rules. |

## 6. Evaluation plan (Step 6)

1. **Off equals baseline.** With the switch off, rerun the 24-case benchmark, 180-cell grid, positioned scenarios and counterfactuals. Results must match the 2026-11-03 baseline exactly (24 cases, 53 picks, nDCG@returned 0.7413, precision@returned 0.7778).
2. **Off vs on, same data.** Pin the run IDs. Report for each changed slot: before, after, both courses' tags, shares used. Report count of changed slots, how many displace an untagged course, and metrics for both settings. Metrics are reported, not used as the pass criterion, because labels were not built with market evidence and must not be tuned.
3. **Contract checks.** Zero contract violations; filled-slot sets, eligibility, prerequisites and `openChoiceSlots` identical in on and off.
4. **Counterfactual.** Formula level (all 39 tagged courses): a Python-heavy synthetic run raises SC1015 and SC3021 and a C++-heavy run raises SC1008, in opposite directions, with no other eligibility change. Slot level: a networking-heavy versus ML-heavy pair, since those courses do appear in candidate pools.
5. **Stability.** Bootstrap the 80 entry postings and report how often the SE picks change. Also report the result with levels `("entry", "mid")` to show the setting's effect.
6. **Safe to enable (proposal for the owner to confirm):** off-reproduction exact; zero contract violations; every changed assignment is reviewed against course content and none is judged clearly worse; changed slots ≤ about 15% of SE slots (the cap 5 simulation gave 2 of 31, 6%); no changed pick displaces an untagged course without a stated reason; the Step 6 counterfactual moves in the expected direction; the bootstrap does not flip most picks.

## 7. Risks

- **Thin evidence.** One run, 80 entry postings, intervals of about ±0.1. Mitigation: cap, minimum counts, pooling up to 3 runs.
- **Catalog evidence is partial.** 35 of the 80 SC courses with descriptions have no tags and many in-demand skills (Git, Docker, CI/CD, testing) have no course. The factor can only favour tagged courses. Untagged courses get 0, not a penalty, but they can still lose a close contest to a tagged one.
- **Popularity bias.** A skill's popularity, not its fit for the student, drives the bonus; trendy skills (Python, cloud) lead. Mitigated by the cap, saturation, and applying it only among eligible career picks. Check whether picks concentrate on a few courses.
- **Seniority and unknowns.** 27% of postings have an `unknown` label and are ignored; the level labels are untuned heuristics. The entry shares differ a lot from senior shares.
- **Source bias.** One source (Indeed Singapore via JobSpy, over-sampled for junior terms), one search set, and a third-party scraper that may change.
- **Extraction recall.** Dictionary matching was built from the same postings; recall on new data is not measured until the 50-posting labelling.
- **Stale data.** The 120-day rule turns the factor off rather than using old demand.
- **Overlap not fully solvable.** Only per-skill counts are stored.
- **Counterfactual gap.** The planned Python-vs-C++ pair does not move real picks (section 3.3).
- **Toggle debt.** Keep one switch and remove it after the decision.

## 8. Sources

Verified means I opened the link and read the page or abstract.

- Frej, Dai, Montariol, Bosselut, Käser. "Course Recommender Systems Need to Consider the Job Market." SIGIR 2024. https://arxiv.org/abs/2404.10876 (verified). Supports: course recommenders should be aligned with the job market, and be explainable; extracting skills from postings and courses is a common pipeline.
- Abdollahpouri, Burke, Mobasher. "Managing Popularity Bias in Recommender Systems with Personalized Re-ranking." FLAIRS 2019. https://arxiv.org/abs/1901.07555 (verified). Supports: popular items are over-recommended and post-processing re-ranking is a standard way to manage it.
- Hodgson. "Feature Toggles (aka Feature Flags)." martinfowler.com. https://martinfowler.com/articles/feature-toggles.html (verified). Supports: toggles carry a testing cost; keep the number small and remove them; experiment toggles need a stable configuration to compare cohorts.
- Burke. "Hybrid Recommender Systems: Survey and Experiments." User Modeling and User-Adapted Interaction 12(4), 2002, DOI 10.1023/A:1021240730564. https://doi.org/10.1023/A:1021240730564 (title, venue and "weighted hybrid computes an item's score from all techniques' results" confirmed from search snippets; the publisher page redirected to a login and was not read). Supports: the additive weighted-hybrid design.
- Brown, Cai, DasGupta. "Interval Estimation for a Binomial Proportion." Statistical Science 16(2), 2001. https://projecteuclid.org/journals/statistical-science/volume-16/issue-2/Interval-Estimation-for-a-Binomial-Proportion/10.1214/ss/1009213286.full (citation confirmed from search results; the page fetch returned empty, so not read). Supports: using the Wilson interval for small-sample proportions, as used for the intervals in section 3.1.

I looked for published guidance on a specific cap size, on IDF for job-skill weighting, and on offline A/B comparison for recommenders. I did not find sources I could verify, so none are cited and the cap and 0.30 reference are presented as judgements.

## 9. Limitations of this review

- One scrape (run 1) and 80 entry postings; no real month-to-month data, so recency pooling is untested.
- The score scale comes from 24 draft-label benchmark requests across six careers; only 13 are Software Engineer. Slot pools were captured from the current code and local database, not from the frozen files, because the frozen files keep only returned picks.
- The assignment simulation is read-only and illustrative. It did not judge course quality, and the benchmark labels were not used.
- Approved tags are the owner-reviewed catalog tags; their accuracy is not independently verified.
- The 120-day, 50-posting, 5-posting and 0.30 values are judgements, not derived from data beyond the intervals shown.
- The exclusion of interest picks, depth, and the family list are design proposals for the owner to decide.
- Two literature sources were confirmed through search listings only (section 8).
