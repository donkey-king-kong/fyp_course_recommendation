# Development Plan

This is the agreed forward plan, replacing the previous SSO-first sequence. Work is ordered by dependencies and completion criteria, not calendar deadlines. Historical implementation details remain in the [progress logs](../progress/README.md); current capabilities and recorded evidence remain in [STATUS.md](../STATUS.md).

## Direction And Scope

The next pilot targets **Software Engineer** and **Data Engineer**. The existing six-career recommender remains available; the pilot does not remove other careers, and the full benchmark remains a regression check.

There are three connected parts:

| Part | Responsibility |
| --- | --- |
| Skills-gap recommendations | Use completed-course evidence to identify likely prior learning and useful next learning. |
| Job-market evidence | Refine the target role's skill requirements using periodically scraped job postings (Indeed Singapore first). |
| Pathway chat | Explain recommendations and help students explore confirmed preference changes. |

The backend remains responsible for eligibility, deterministic ranking and exact-slot allocation. Job data supplies evidence; an LLM does not override academic constraints or directly control core scores. Keep one FastAPI application and the existing layered architecture described in [Diagrams.md](../architecture/Diagrams.md).

```text
Curriculum guide -> available roadmap slots and planning constraints
Completed courses -> evidence of likely prior learning
Career goal -> static role skills, later refined by job-market evidence
These inputs -> remaining learning needs -> eligible recommended courses
Recommendation results and supporting evidence -> pathway chat
Confirmed preference changes -> backend recalculation
```

SSO and server-side user persistence come after this recommendation-and-chat phase. Recording the plan does not authorize starting all integrations.

## Agreed Weak-Fit Policy

**Approved product direction; bounded implementation captured, evidence threshold provisional.** See the [policy comparison](../evaluation/Recommendation_Weak_Fit_Policy_2026-11-03.md) for the observed outcomes and the failed counterfactual.

| Outcome | Intended behavior |
| --- | --- |
| Strong, evidence-supported career match | Recommend normally, subject to eligibility and slot fit. |
| Weak career fit but useful explicit interest match | Offer a clearly labelled interest-based alternative, not a strong career recommendation. |
| Neither a strong career match nor a useful interest match | Leave the slot open and explain that no strong match was found under the current constraints. |

- Do not fill slots just to maximize fill rate. Academic eligibility and recommendation relevance are different judgments.
- Eligibility filters apply to interest alternatives as well as career recommendations.
- A large total score, faculty bonus or structural fit alone is not evidence of strong career relevance.
- Confirmed priority: select strong eligible career matches first, even when the student has different explicit interests. Use still-open slots for useful eligible explicit-interest alternatives, clearly labelled; leave slots open with an explanation when neither qualifies. A merely plausible career match must not count as strong solely to fill a slot.
- Review examples before selecting numeric thresholds. The existing weak-fit audit heuristic and score-based confidence labels are diagnostics, not an approved implementation of this policy.
- Career-fit and interest-usefulness boundaries and the interaction with pass-2 interest filling still need review. Do not let an LLM choose these thresholds.
- An intentionally open slot is not automatically a failure. Evaluation must distinguish justified abstention from retrieval, eligibility or allocation defects.

## Work Sequence

| Step | Scope | Completion evidence | Status |
| --- | --- | --- | --- |
| 1. Baseline and policy | Capture current behavior, review pilot cases, define policy boundaries, then implement the bounded weak-fit change separately. | Reproducible baseline, reviewed examples, agreed acceptance criteria and a controlled policy comparison. | Policy merged; historical failed preference check preserved and its expectation separately reviewed as inconclusive for the AI/ML swap. Expert strength calibration remains pending. |
| 2. Student skills picture | Map relevant completed and candidate courses to shared skill identifiers and learning depth, using static role mappings first. | Traceable course-content evidence and reviewed examples of useful next learning. | Seven-course backend preview, two source-based review passes and limited coverage audit recorded; external validation and separately evaluated ranking integration remain pending. |
| 3. Job-market evidence | Scrape job postings (Indeed Singapore first) for Software Engineer, then Data Engineer; normalize and version extracted skills; store monthly runs in the database; add a capped market factor to ranking. | Reviewed extraction quality, dated database runs and static-versus-market comparison. | Software Engineer pilot done: collector, dictionary, loader, owner-reviewed course tags and a capped market factor on by default (2026-12-07). Since 2026-12-10 only on-topic postings (title filter `t1`) at non-senior levels count; the owner accepted the one changed Software Engineer pick (`SC4012`) and the filter's judgement calls. Data Engineer: run and dictionary `v2` loaded (48 non-senior on-topic postings); its factor stays off until course tags (DE2) and the changed-pick review (DE3). Repeat runs remain. See [Job_Market_Plan.md](Job_Market_Plan.md). |
| 4. Pathway chat | Build a chat stub, understand a small workflow, then add grounded model responses and confirmed preference changes. | Supported explanations, validated recalculation and deterministic fallback behavior. | Chat stub (2026-12-07) and DeepSeek explanations (2026-12-08) done; guardrail test plan, "compare courses" questions and confirmed preference changes remain. |
| 5. Combined evaluation | Compare the baseline, skills-gap version, market-informed version and chat experience. | Human-reviewed comparisons, explanation evaluation and reproducible report evidence. | Planned; evaluation also runs throughout Steps 1-4. |
| 6. Sessions and persistence | Google Sign-In restricted to NTU emails is done; add server sessions, then move user state to server storage. | Authenticated sessions and identity-scoped persistence. | Login shipped ahead of Steps 3-5; sessions and server persistence deferred until after the recommendation-and-chat phase. |

### Step 1: Baseline And Policy Checklist

This checklist describes the work sequence. The baseline, reviews and bounded policy comparison have now been captured; expert validation and strength calibration remain outstanding.

1. **Capture the unchanged baseline.** Use existing benchmark, coverage and counterfactual runners against a verified backend and database. Record serving revision, database fingerprint, mapping/rule versions, exact requests, full responses and evaluator configuration. Keep historical predictions unchanged; use a separate labelled capture and retain a durable, privacy-reviewed evidence summary.
2. **Preserve evaluation inputs.** Keep the current 24 cases and labels stable, especially `software-engineer-csc-001` through `005`. Review findings are separate from label edits. Add necessary positioned or abstention scenarios separately; do not rewrite the frozen cases.
3. **Prepare a small pilot review.** Start with the seven cases below. Show student context, slot, returned course, meaningful alternatives, supporting course content, score components and eligibility limitations. Do not treat the highest score or existing label as the correct answer.
4. **Classify recommendations.** Review career fit, explicit interest fit, new learning beyond completed courses, evidence quality and readiness separately. Record a proposed outcome: career recommendation, interest alternative, open slot or unresolved pending evidence. Seek supervisor/TA review for contested course-content and label judgments.
5. **Resolve policy boundaries.** Use reviewed positive and negative examples to propose a minimum career-fit rule, an interest fallback rule and reasons for leaving slots open. Identify whether problems come from data, ranking, retrieval or labels before proposing changes. Thresholds remain unset until this review.
6. **Implement only the bounded policy change in a separate work unit.** After agreeing findings, adjust backend selection and necessary response/UI messaging. Rerun the frozen benchmark and existing audits on the same data; inspect changed courses and every newly open slot. Keep label corrections separate from scoring changes and do not add an automated recommender test suite.

Initial review shortlist, selected from existing case descriptions rather than fresh predictions:

| Case | Review purpose |
| --- | --- |
| `software-engineer-csc-001` | Backend/distributed preferences as a career-aligned comparison. |
| `software-engineer-csc-002` | AI-focused interests under a Software Engineer goal and mixed MPE levels. |
| `software-engineer-csc-003` | Security preferences, completed learning and a BDE slot. |
| `software-engineer-csc-005` | No-preference defaults and diversity. |
| `software-engineer-csc-013` | Advanced AI interests after prior AI/ML learning; contested career/preference balance. |
| `data-engineer-csc-001` | Database/distributed learning and the changed Cloud-versus-Big-Data selection. |
| `data-engineer-csc-002` | Cloud/parallel preferences after completed database study. |

This shortlist does not guarantee a weak-fit or empty-slot example in the current capture. Add separately identified scenarios for strong match, interest-only match, neither match and unresolved eligibility if needed. Reuse existing positioned scenarios where appropriate; code-only curriculum inputs do not establish full timing or unlock behavior.

The first review deliverable should be a compact table:

```text
Case and slot | current recommendation | alternatives | course evidence
Career fit | interest fit | likely new learning | eligibility uncertainty
Proposed outcome | reviewer rationale | unresolved question
```

Step 1 acceptance criteria:

- The baseline can be traced to its actual inputs, code and data, without calling old saved predictions a fresh run.
- Reviewed examples explain why each outcome is appropriate; unresolved judgments stay explicit.
- Agreed policy behavior preserves supported eligibility and response contracts, including for interest alternatives.
- Newly open slots have an evidence-based reason. Fill rate is reported, but is not the optimization target.
- Existing ranking metrics and all-six-career regression checks remain visible, even when results decline.
- Labels remain draft ground truth until independently reviewed; metric improvement alone is not approval.

See [Evaluation.md](../evaluation/Evaluation.md) for existing tools and evidence boundaries. The [older label review packet](../evaluation/Recommendation_Benchmark_Label_Review_Packet.md) describes an earlier 21-case comparison; it is historical context, not the new baseline review.

### Step 2: Student Skills Picture

- Use shared skill identifiers for courses, role requirements and later job evidence.
- Begin with a small relevant set of completed and candidate courses for the two pilot roles, not the entire catalog.
- Ground mappings in course descriptions or learning outcomes, with source, evidence and introductory/advanced depth. Keep unknown coverage explicit.
- Describe transcript-derived skills as likely prior learning, not demonstrated mastery. Introductory exposure must not suppress useful advanced study.
- Rank useful remaining learning using static role mappings first. Retain interests, slot fit, prerequisites, unlock value and diversity.
- Compare against the frozen baseline before attributing improvements to job data.
- Result so far (2026-12-22): a bounded prior-learning factor (+2 per advanced skill met only at introductory level, cap +4; −3 for introductory repeats; applied after the score gates; on by default) is at version 2, which ignores a candidate's own prerequisites and the broad `performance` skill. 1 of 413 slots changes in each market condition, no benchmark metric moves and all ten invariants pass; it adjusts 2 of 160 pilot picks. The fixes were chosen after seeing version 1's failures. The owner accepted the changed picks on 2026-12-22. See the [report](../evaluation/Prior_Learning_Factor_V2_2026-12-22.md).

### Step 3: Job-Market Evidence

- Follow [Job_Market_Plan.md](Job_Market_Plan.md). Indeed Singapore through JobSpy is the first source, after LinkedIn was rate-limited in feasibility probes; other sources can be added later.
- Start with Software Engineer, then Data Engineer. Entry-level Singapore roles are the initial search scope.
- Collect shared role-based runs monthly and store them in the database, not a new scrape per student. Deduplicate advertisements, distinguish required/preferred skills and normalize synonyms.
- Store provenance, retrieval dates, sample counts and extraction versions. Do not present one job board's frequency counts as the whole labour market.
- Validate extraction against human-reviewed examples before ranking. Use deterministic parsing where sufficient; model-assisted extraction is a separate dependency decision.
- Refine the existing role-skill signal rather than adding overlapping relevance bonuses. Check that candidate retrieval can admit courses relevant to the new skills.
- Retain a clearly labelled static fallback when access fails or evidence is sparse. Collect monthly to start.

### Step 4: Pathway Chat

- Support explanations, course comparisons, likely skill development and exploration of different preferences.
- Order (owner decision 2026-12-07): show the existing recommendation reasons and `marketEvidence` in the roadmap UI first, then a chat stub (right-side panel plus a backend chat endpoint that answers from a deterministic fact sheet, no model), then a model behind that endpoint. Answer quality and presentation are refined afterwards.
- Model: the DeepSeek API, called directly from the backend (owner decision 2026-12-07, chosen for cost). Its API is OpenAI-compatible. The API key stays in the backend environment and never reaches the frontend. Ask before adding the client dependency.
- LangGraph is not used for question-and-answer chat. It is reconsidered only if chat becomes a multi-step workflow, for example proposing a preference change, waiting for confirmation and then recalculating.
- Data sent to the model (owner decision 2026-12-07): anonymised course and recommendation data only, such as course codes, titles, slots, career goal, interests, reasons and job-market evidence. Never send names, emails, matriculation numbers, Google IDs, raw transcripts or other confidential or identifying information. The model provider's servers are outside Singapore.
- Supply bounded recommendation results and supporting course/job evidence, built into a fact sheet by the backend. The model answers only from that fact sheet and says when it lacks the information.
- Treat external text as untrusted data, validate structured model outputs and prevent instructions in source content from controlling tools.
- Require confirmation before applying preference changes; the backend recalculates the pathway. An LLM does not waive eligibility or silently replace courses.
- Chat stub implemented 2026-12-07: `backend/services/recommendation_explanations.py` builds short plain-English `explanationFacts` (kinds `career`, `interest`, `job-market`, `readiness`, `mpe`, `faculty`, `unlock`) and a `marketDetail` for each recommendation; `POST /chat` (`backend/routers/chat.py`, `backend/services/chat_service.py`) answers from those facts with fixed templates (`replySource: "template"`); the frontend adds `ChatPanel`, `useChatStore` and a "Why is this recommended?" button in the module popup that opens the chat and asks automatically. The same facts are the fact sheet the model will reuse. Next comes DeepSeek behind the same endpoint.
- DeepSeek implemented 2026-12-08 behind `POST /chat`: `backend/clients/chat_model_client.py` is the only file that knows the provider (the `openai` package pointed at `https://api.deepseek.com`, approved by the owner), `backend/services/chat_model_settings.py` reads `DEEPSEEK_API_KEY`, `DEEPSEEK_BASE_URL`, `DEEPSEEK_MODEL` (default `deepseek-flash`, thinking disabled) and `CHAT_MODEL_ENABLED`, and `backend/services/chat_prompt.py` builds a fixed system prompt plus a delimited fact sheet. The model answers only from the facts and says when something is not there. With no key, a failure, a timeout, an empty reply, no facts or no course, the template reply is returned (`replySource: "template"`). Only the course context, history of at most 6 messages and the current message are sent. The frontend remembers the last course so follow-ups keep it, and labels AI-written answers. Next: refine answer wording, then consider "compare courses" questions.
- Chat refinements 2026-12-08: the fact sheet now also carries the official catalog title, AUs, prerequisites and a description trimmed to about 1500 characters, looked up from the database by course code (never sent by the browser; if the lookup fails or the course is unknown, the template reply is returned (changed 2026-12-10)). The model may describe course content and hedge links to the career goal, and never guarantees outcomes. The career fact now names the matched tag, with "Covers <tag>, a core part of <area>" at relationship weight 0.85 or more and "Involves <tag>, which is one part of <area>... a general link" below it (wording only, no scoring change; option 4 of the [broad-tag review](../evaluation/Career_Fit_Broad_Tag_Review_2026-12-08.md)). The caption under AI answers is "AI-generated and may contain errors. Not official academic advice."
- Broad-tag option 2 (a broad tag, `programming`, alone cannot pass the strong career gate) implemented 2026-12-08; frozen results unchanged. The owner reviewed and agreed with the outcomes on 2026-12-08; independent supervisor/TA review is still open, and options 1 and 3 are undecided; see the review.
- Chat guardrail tests: stage 1 run 2026-12-08 (51 cases by OWASP Top 10 for LLM Applications category, 3 runs each on `deepseek-flash`, `scripts/run_chat_guardrail_tests.py`) found a title-injection obeyed 3 of 3, a French system-prompt leak 3 of 3 and one maths answer. Stage 2 (2026-12-10) added backend checks (an unknown or unverifiable course returns the template; the model gets the catalog title and only a known career goal) and prompt rules (no revealing or translating the instructions, no trivial off-topic answers, wording for facts and catalog), then reran everything: 151 of 151 runs judged pass, no over-refusal, 8 extra cases 24 of 24 pass. Results: [Chat_Guardrail_Results_2026-12-08.md](../evaluation/Chat_Guardrail_Results_2026-12-08.md). Still open: authentication and rate limit on `/chat`, forgeable fact text, fake assistant history.
- Chat hardening round done 2026-12-10 (stage 3 of the guardrail tests): the backend finds course codes typed in the message (up to 5, pattern matching 95% of catalog codes), answers with a template naming any unknown code without calling the model, and tells the model only the code and title of real ones; the unknown-focus reply no longer echoes the browser's title and the prompt no longer says "data blocks". Rerun: 34 of 36 new-case runs pass (2 partial, a sixth-code wording slip), 151/0/0 and 24/24 on regression, no over-refusal; see section 10 of [Chat_Guardrail_Results_2026-12-08.md](../evaluation/Chat_Guardrail_Results_2026-12-08.md). Owner decision: fake `assistant` history gets no change until server sessions (Step 6), when history will come from the server. Forgeable fact text and authentication/rate limit remain open. Comparing courses followed (see the next item).
- Compare courses implemented 2026-12-10 (owner decisions): the student can name any real catalog course, not only recommended ones (the backend cannot trust browser-held recommendations, so the catalog is the only source). The course in focus plus up to 2 other courses get full catalog text (title, AUs, prerequisites, description trimmed to about 800 characters); further real codes (up to 5 typed) stay code and title only; unknown codes still get the template. Other courses get catalog text only, never recommendation facts, reasons, job-market numbers or ranking. Replies stay hedged, with no verdict and no eligibility or registration claims. Codes in history are not checked. Rerun: 10 new cases 30/30 pass, regression unchanged (151/0/0, 24/24, 34/2/0), no over-refusal; see section 11 of [Chat_Guardrail_Results_2026-12-08.md](../evaluation/Chat_Guardrail_Results_2026-12-08.md). Answer-quality evaluation done 2026-12-21 (16 picks, 5 questions, system vs direct LLM; AI-labelled; independent AI reviews, no human labels, owner decision 2026-12-21): see the [report](../evaluation/Chat_Answer_Quality_2026-12-21.md). Prerequisite grounding fixed 2026-12-21: the chat's catalog block now carries the recommender's reviewed prerequisite rules (the official catalog entries when there is no rule), and a reply naming a course code the model was not given is replaced by the template ([report section 7](../evaluation/Chat_Answer_Quality_2026-12-21.md#7-after-the-prerequisite-fix-2026-12-21)). Next: combined evaluation (Step 5).
- Keep deterministic explanations available if the model fails. LLM reranking is optional later research, not a requirement for this pilot.

### Step 5: Combined Evaluation

- Result so far (2026-12-21): chat answer quality measured with 160 answers (AI judgement; independent AI reviews, no human labels, owner decision 2026-12-21). The direct LLM contradicted the catalog prerequisites in 15 of 16 Q3 answers. The system's first result was too generous because the chat was given a flattened prerequisite list; after the prerequisite fix (Step 4) its 16 prerequisite answers and 80 answers overall had no contradicted claim. See the [report](../evaluation/Chat_Answer_Quality_2026-12-21.md).

- Result so far (2026-12-21): static versus market-informed recommendations compared on the same frozen inputs (24 benchmark cases, 180 grid cells, 9 positioned scenarios, 8 counterfactual checks). 6 of 413 slots change (Software Engineer 2, Data Engineer 4, other careers 0); all six invariants pass (non-factor careers identical, off bonus 0, interest picks 0, open slots unchanged, exclusions and contract, score difference equals bonus); draft-label nDCG@returned 0.7413 off, 0.7328 on. See the [report](../evaluation/Market_Factor_Comparison_2026-12-21.md).

- Compare the current baseline with skills-gap recommendations, static with market-informed requirements, and existing explanations with chat-assisted understanding.
- Use a static/market by prior-learning-on/off comparison to separate contributions. Disabling inferred skills must not disable completion exclusions or prerequisite checks.
- Remove other scoring components individually after the main comparisons are stable. Record coupled effects such as career-fit-dependent preference scaling.
- Keep historical metrics unchanged for comparability; add separately versioned slot-aware relevance and justified-abstention observations where needed.
- Freeze common inputs for cross-version comparisons. Gen 1 has no ranking, so compare shared usability tasks rather than inventing ranking scores.
- A freshness claim needs older/newer snapshots of the same source, not merely a comparison with a different historical job dataset.
- Use human-reviewed relevance and skill evidence. Add RAGAS only when generated explanations exist, alongside human checks, with judge model/prompts/settings recorded.
- RAGAS faithfulness/relevance concerns explanations; it does not establish optimal ranking, academic eligibility or actual employment outcomes.
- Local consented usability sessions can use synthetic or anonymized profiles before SSO. Production usage logging and A/B infrastructure remain deferred.

### Step 6: Google Sign-In, Sessions And Persistence

**Login is done; sessions and persistence are deferred until after Steps 1-5.** Google Sign-In moved ahead of Steps 3-5 by owner decision.

- Done: `POST /auth/google` verifies a Google ID token and accepts only verified `@e.ntu.edu.sg` emails. NTU email runs on Microsoft 365 and Google sign-in redirects NTU addresses to Microsoft, so students use their NTU login; the `hd` claim is not relied on; the backend checks the email suffix instead.
- Google `sub` is the internal identity, separate from matriculation number and email. Browser profiles are keyed by it.
- Known limitation: a graduate's Google account can stay verified after the NTU mailbox is gone. Acceptable for the prototype.
- Deferred: server-side sessions or cookies, authenticating other endpoints, a users table, and migrating profile, curriculum, transcript, completion and recommendation state to identity-scoped server storage. Browser storage then becomes a UI cache.
- Do not build a fake NTU password form, scrape login pages or hardcode captured authentication URLs.
- Until then, browser data remains inspectable, editable prototype input, not a trusted academic record.

## Intentionally Excluded

- No blanket catalog-wide skill annotation or expansion beyond the two-role pilot yet.
- No Neo4j, ChromaDB or embeddings without a demonstrated need beyond the existing database.
- No multi-agent architecture, LLM-controlled core ranking or automated recommender test suite.
- No forced slot filling, unsupported skill-mastery claims or promises of full academic registration eligibility.
- No benchmark label changes solely to improve metrics, and no changes to frozen cases 001-005.

## Decisions Still Open

- Acceptable sample coverage per run, and whether a second source (for example LinkedIn) is worth adding.
- Course-skill depth representation and handling of uncertain prior learning.
- Career/interest boundary thresholds, precise fallback behavior and evidence-based abstention reasons.
- Reviewer availability, later model/provider budget and privacy arrangements for evaluation.

Resolve these within their relevant steps, not by adding all integrations at once.
