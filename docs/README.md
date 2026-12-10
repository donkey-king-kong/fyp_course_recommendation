# Documentation Guide

Start with [current status](STATUS.md). Project rules live in the root [AGENTS.md](../AGENTS.md), and startup commands live in the root [README.md](../README.md).

## Where To Find Things

| Document | Purpose |
| --- | --- |
| [STATUS.md](STATUS.md) | Current capabilities, next priorities, unresolved issues, and deferred work |
| [Progress index](progress/README.md) | Active development log and earlier history |
| [Mistakes.md](Mistakes.md) | Past process mistakes and lessons |
| [Diagrams.md](architecture/Diagrams.md) | Short architecture and request-flow guide |
| [SYSTEM_OVERVIEW.md](architecture/SYSTEM_OVERVIEW.md) | Detailed architecture and presentation reference |
| [PRODUCT.md](architecture/PRODUCT.md) | Student workflow and product principles |
| [Frontend_design.md](architecture/Frontend_design.md) | Frontend design guidance |
| [Development_Plan.md](plans/Development_Plan.md) | Milestone order, SSO planning, and future evaluation options |
| [Job_Market_Plan.md](plans/Job_Market_Plan.md) | Job-market evidence pipeline and Data Engineer extension |
| [Research_Paper_Plan.md](plans/Research_Paper_Plan.md) | Recommended paper direction (UMAP 2027, IUI 2028), not started |
| [Evaluation.md](evaluation/Evaluation.md) | Evaluation methods and recorded results |
| [Technical audit](evaluation/Recommendation_Technical_Audit.md) | Recommendation implementation and evidence boundaries |
| [Benchmark review packet](evaluation/Recommendation_Benchmark_Label_Review_Packet.md) | Candidate and explanation-label review material |
| [Past FYP comparison](references/FYP_Projects_Comparison.md) | Reference projects and their approaches |
| [PR template](workflows/PR_template.md) | Shared PR body format |
| [PR skill](../.agents/skills/create-project-pr/SKILL.md) | Project PR preparation and publication procedure |

## Maintenance

- Replace outdated information in `STATUS.md` after a coherent work unit; keep it short.
- Append implementation details and verification to the active progress log.
- When a log becomes cumbersome, close it, start the next numbered log, and update the progress index. Preserve closed logs.
- Update this guide and live navigation links when documents move. Historical paths in closed logs and mistake entries retain their original context.
- Paths to source code, data, and commands in documentation are relative to the repository root unless explicitly stated otherwise. Markdown navigation links are relative to their containing document.
- Detailed architecture and evaluation documents can contain older snapshots. Current status and relevant source inspection take precedence over historical numbers.
