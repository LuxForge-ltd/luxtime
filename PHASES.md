# Phase Ledger

Handoff record for agent work in this repository, as required by LuxForge [AI Agent Governance](https://github.com/LuxForge-ltd/pillars/blob/main/standards/ai-agent-governance.md#phase-ledger). Read this before starting work; update it as part of each approved commit.

- Repository: `LuxForge-ltd/luxtime`
- Integration branch: `dev`
- Current version: see `VERSION`

## Approved Plans

_None recorded yet. Record each approved plan here: what was approved, by whom, when, and where._

## Phases

| Phase | Branch | Status | Version | Pull request | Commit approval |
| --- | --- | --- | --- | --- | --- |
| 01 | `phase-01-sync-agent-governance` | Merged | 0.0.2 | opened by Sync-RepoGovernance.ps1 | Operator ran the sync with -OpenPullRequest, 2026-10-15 19:12 UTC |
| 02 | `phase-02-sync-agent-governance` | Merged | 0.0.3 | opened by Sync-RepoGovernance.ps1 | Operator ran the sync with -OpenPullRequest, 2026-10-16 12:47 UTC |
| 03 | `phase-03-sync-agent-governance` | Merged | 0.0.4 | opened by Sync-RepoGovernance.ps1 | Operator ran the sync with -OpenPullRequest, 2026-10-18 21:01 UTC |
| 04 | `phase-04-sync-agent-governance` | Merged | 0.0.5 | opened by Sync-RepoGovernance.ps1 | Operator ran the sync with -OpenPullRequest, 2026-11-15 01:32 UTC |
| 05 | `phase-05-continue-main-version` | Merged | 0.1.1 | see pull requests | Ben, 2026-11-15 01:25 UTC, Pillars project thread "Finish all phases and deploy via Joyeuse" (overnight approval to build, merge and deploy) |
| 06 | `phase-06-sync-agent-governance` | Merged (`b60701a`) | 0.1.2 | [#6](https://github.com/LuxForge-ltd/luxtime/pull/6) | Ben, 2026-11-26, plan "Approve, run all" (LuxDBDiagram session "LuxForge Delivery work board rollout"), recorded in Pillars PHASES.md under Approved Plan: Centralised Work Management; sync run 2026-11-27 13:26 UTC |
| 07 | `phase-07-record-merged-syncs` | Merged (`62a1073`) | 0.1.3 | [#7](https://github.com/LuxForge-ltd/luxtime/pull/7) | Ben, 2026-11-27, question card "Approve all, with merges" (LuxDBDiagram session "LuxForge Delivery work board rollout"), recorded in Pillars PHASES.md under Approved Plan: Centralised Work Management; sync run 2026-11-27 18:28 UTC |
| 08 | `phase-08-sync-agent-governance` | Merged (`cb667e0`) | 0.1.4 | [#8](https://github.com/LuxForge-ltd/luxtime/pull/8) | Ben, 2026-11-30, LuxDBDiagram session "LuxForge Delivery work board rollout": the Jira cut-over ("Straight after") authorises this agent policy 2.7.0 sync and its merge once checks pass (LFD-516); sync run 2026-11-30 18:07 UTC |
| 09 | `phase-09-sync-agent-governance` | Merged (`5f8cf7d`) | 0.1.5 | [#9](https://github.com/LuxForge-ltd/luxtime/pull/9) | Pillars Transformation Commission (Jira LFD-757, LFD-768), approved by Ben as one sequence with standing commit, push and pull request approval, 2026-12-15 07:59 UTC, Claude project Core - Pillars/Foundry/Tower, thread Transform Pillars into the company reference; merges need his word; sync run 2026-12-15 08:57 UTC; updated to agent policy 2.9.0 before merging, on Ben's word of 2026-12-15 09:44 UTC in the same thread (CR-0018 approved) |
| 10 | `phase-10-sync-agent-governance` | Merged (`9c02f9e`) | 0.1.6 | [#10](https://github.com/LuxForge-ltd/luxtime/pull/10) | Ben, 2026-12-21 10:28 UTC, decision card in thread Remove Claude Code attribution across LuxForge (plan approved as a sequence); sync run 2026-12-21 19:40 UTC |
| 11 | `phase-11-sync-agent-governance` | Merged (`e451e49`) | 0.1.7 | [#11](https://github.com/LuxForge-ltd/luxtime/pull/11) | Ben, 2026-12-24 13:42 and 13:46 UTC, project chat: propagate the updated agent governance instructions across the entire estate; see Pillars PHASES.md; sync run 2026-12-24 16:35 UTC |
| 12 | `phase-12-api-history-totals` | PR open | 0.1.8 | [#12](https://github.com/LuxForge-ltd/luxtime/pull/12) | Python-first register and wave 2 fixes (Jira LFD-901) approved by Ben, 2026-12-23 12:06 UTC (card "Approve as recommended", Claude project Core - Pillars/Foundry/Tower, thread "Audit LuxForge for non-Python processing"); standing approval of 2026-12-26 19:46 UTC to commit, open and merge validated dev work. History list, period filter, totals and session values, CSV export and project search now come from the API (`GET /api/history`, `GET /api/history/export`, `GET /api/projects?search=&active=`); the web only shows them. Checks (cloud container, PostgreSQL 16): pytest 39 passed with integration on (`tests/test_session_monitor.py` is Windows-only, not collected); web typecheck, lint, build pass; browser run against the real API: project search, Today totals (1 session, 45m, £37.50) and CSV download. A device run is owed |
| 13 | `phase-13-sync-agent-governance` | PR open, awaiting operator merge | 0.1.9 | opened by Sync-RepoGovernance.ps1 | Ben, 2026-12-26 19:46 UTC, project chat (standing development approval); policy 2.12.0 sync after Pillars #151 merged 2026-12-28; sync run 2026-12-28 20:21 UTC |

## Handoff Notes

_Anything the next agent needs to continue safely._

- `main` was already at 0.1.0 (matching `pyproject.toml`) while `dev` counted from 0.0.1, so `dev` now continues from `main` at 0.1.1. The next phase takes 0.1.2.
