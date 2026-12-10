# Research Paper Plan

Status: direction recommended 2026-12-10, not started. The supervisor (Mr. Ong) has not been consulted yet and no paper tooling has been built. Venue deadlines below are estimates from past years and are **unverified**; check each venue's call for papers before planning around them.

Constraints: the owner graduates around May 2027 and works full-time on an internship (about 10 to 15 hours a week for the FYP).

## Summary

Two papers, in order. Paper 1 is a small, early paper that builds the tooling and the motivation for Paper 2, the main paper.

```text
Paper 1 (UMAP 2027, March): direct LLMs give students false reasons and invalid picks; grounding fixes both
        ↓  supplies the motivation, the direct-LLM baseline and the fact-checking tools
Paper 2 (IUI 2028, August to October 2027): does grounded, explained, critiquable advice help students decide?
```

## First step: literature check (3 to 4 hours)

Before building anything, search Google Scholar and the ACM Digital Library (UMAP, IUI, CHI, AIED; 2023 to 2026) for:

- LLM course or academic advising with checked or grounded explanations;
- user studies comparing recommender explanations against direct LLM chat;
- conversational critiquing in education or course planning.

If someone has already published the Paper 2 study, revise this plan before building.

## Paper 1: UMAP 2027 demo or late-breaking result

- Deadline: about 2027-03-22 (demos and late-breaking results; unverified). The full-paper deadline (about January) is too early.
- Direction: grounding the **explanations**, not only the picks.
- Core claim: an LLM asked directly gives students false reasons (wrong prerequisites, invented course content, invented job-market claims). A system that only lets the LLM explain checked facts removes these.
- What it shows:
  - the system: recommendations built from the student's own curriculum guide and transcript, capped and traceable job-market evidence, and an LLM limited to explaining checked facts;
  - main experiment (no participants): for the same anonymised student profiles, count false statements in explanations from a direct LLM versus this system;
  - supporting result: invalid picks from the direct LLM (unmet prerequisites, wrong slots, made-up course codes).
- Prior work: plan validity is already covered (KnowPlan, arXiv 2608.06530; Ma and Hahsler, AAAI Spring Symposium 2025; SmartCourse; TRACE-CS). Cite them for the invalid-picks result. No work found checks whether the **reasons** given to students are true.
- Value: modest but real. Limits: one university and one programme, and a demo or late-breaking paper is a small publication.
- Tooling to build:
  - a validity checker that reuses `backend/services/prerequisite_rules.py` and the slot rules;
  - a direct-LLM baseline script (DeepSeek asked for picks and reasons, anonymised profiles only);
  - an explanation fact-checker (each claim checked against the catalog, prerequisites and stored market evidence).

## Paper 2: IUI 2028 full paper (main goal)

- Deadline: full papers around August to October 2027 (unverified).
- Direction: a controlled user study of how students make elective choices.
- Core claim: students make better, more confident elective choices with grounded, explained and critiquable recommendations than with a plain list or a direct LLM chat.
- New feature to build: conversational critiquing. The student states a preference in chat, confirms it, the backend re-ranks, and the UI shows what changed and why. This follows the existing rule that the backend recalculates and the LLM never scores.
- Study: 24 students, within-subjects, three conditions:
  - a plain recommendation list;
  - the full system (grounded, explained, critiquable);
  - a direct LLM chat.
- Measures: decision quality (valid and suitable choices), trust and transparency, workload, and how students use critiquing.
- Prior work: no published study found that compares grounded, explained course recommendations against direct LLM advising with real students. Existing LLM course or advising studies are pilots with 6 to 11 people or rating surveys. Conversational critiquing has user studies in other domains (for example restaurants and music) but none found for course planning.
- Value: clear. Students already use general chatbots to plan courses, so whether that is worse is a practical question.
- Needs: ethics approval for the user study (apply early), participant recruitment, and the critiquing feature.

## Draft message to Mr. Ong (not sent)

> Dear Mr. Ong, I would like to turn the FYP into two papers. First, a UMAP 2027 demo or late-breaking paper (around March) showing that a general LLM asked directly gives students false reasons for course picks (wrong prerequisites, invented content or job claims), while our system only lets the LLM explain checked facts. No participants are needed. Second, an IUI 2028 full paper (around August) with a 24-student study comparing a plain list, our grounded and critiquable system, and a direct LLM chat on decision quality and trust. Could we discuss whether this direction suits the FYP, and whether you could advise on ethics approval for the study? Thank you.

## Open decisions

- Supervisor agreement on the direction.
- Whether to submit Paper 1 at all, or go straight to Paper 2.
- Ethics approval route and timing for the Paper 2 study.
