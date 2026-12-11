# Efanntyo

[![Tests](https://github.com/efanntyo/efanntyo/actions/workflows/tests.yml/badge.svg)](https://github.com/efanntyo/efanntyo/actions/workflows/tests.yml)

## Software development and applied AI

I build web applications, backend services and automation, and work on applied AI projects. My independent part-time software development experience dates to 2018. I have an electrical engineering background and experience collaborating remotely with international clients.

Based in Tangerang, Indonesia (UTC+7). Open to scoped remote freelance collaborations alongside my primary role; availability is agreed per engagement.

## Technical focus

- **Programming:** Python, JavaScript, TypeScript, PHP, C++, SQL and Java.
- **Backend and web:** Node.js, Express.js, React, Vue.js, Next.js, Laravel, MySQL and MongoDB.
- **Applied AI:** NLP, LangChain, RAG, PyTorch and computer vision.
- **Software quality:** debugging, black-box testing, regression testing, UI validation and technical handover.
- **Other development:** Unreal Engine C++, MetaTrader 5/MQL5, React Native and Flutter.

## Runnable portfolio labs

| Project | Demonstration | Run locally |
| --- | --- | --- |
| [Gymflex API Lab](https://github.com/efanntyo/gymflex-server-) | Strict TypeScript booking API, SQLite, member-token ownership/expiry and runnable demos | `npm run demo` |
| [LMS Retrieval Lab](https://github.com/efanntyo/LMS-laravel-) | BM25 evidence/citations, local HTTP adapter and labeled evaluation | `python demo.py` |
| [Python Data Quality Lab](https://github.com/efanntyo/python-data-quality-lab) | Schema-driven CSV checks, complete duplicate rejection, deterministic quality reports | `python3 demo.py` |
| [Maintenance Queue Simulation](https://github.com/efanntyo/efanntyo/tree/main/experiments/maintenance) | 30-seed queue, workload/repair/arrival-pattern sensitivity and bootstrap intervals | `python3 experiments/maintenance/demo.py` |

![Synthetic multi-seed maintenance queue comparison](experiments/maintenance/batch_comparison.svg)

Open each project for its clone/setup instructions, a self-checking walkthrough and an engineering contribution map.

The maintenance lab also includes a [270-scenario workload evaluation](experiments/maintenance/SENSITIVITY.md) with a chart and a one-command verification walkthrough: `python3 experiments/maintenance/demo_sensitivity.py`.

A separate [repair-duration evaluation](experiments/maintenance/SERVICE_VARIABILITY.md) compares three equal-mean service models using paired workloads, realized repair totals and uncertainty intervals. Verify it with `python3 experiments/maintenance/demo_service_variability.py`.

The [arrival-pattern evaluation](experiments/maintenance/ARRIVAL_PATTERNS.md) holds repair work fixed while comparing uniform, regular and two-burst timing. Run `python3 experiments/maintenance/demo_arrivals.py` to verify all 270 scenarios and the original uniform baseline.

The [waiting-job policy comparison](experiments/maintenance/POLICIES.md) demonstrates why lower average wait can coexist with longer waits for long repairs. Verify all 180 paired scenarios with `python3 experiments/maintenance/demo_policies.py`.

The [verified maintenance timeline](experiments/maintenance/POLICY_TIMELINE.md) shows the same 40 jobs under both scheduling policies, including job 16's longer wait despite a lower average. All service intervals, work after shift end and the shared time scale are visible.

![Verified synthetic maintenance timelines](experiments/maintenance/policy_trace_comparison.svg)

A separate [aging-policy evaluation](experiments/maintenance/AGING.md) tests a 60-minute waiting-age override on the same 30 paired synthetic workloads. It reports the average/maximum-wait trade-off against both FCFS and shortest-available repair; the threshold is a dispatch priority, not a deadline guarantee.

An additional [Webhook Failure Lab candidate](experiments/webhook-failure/README.md) is under development inside this repository. Compare the [raw manual-replay baseline](experiments/webhook-failure/VERIFYING_REPLAY.md) with the new [process-local completion ledger](experiments/webhook-failure/REPLAY_LEDGER.md). The optional [SQLite receipt adapter](experiments/webhook-failure/SQLITE_REPLAY.md) now demonstrates restart recovery between settled attempts; interrupted active events remain blocked. The [read-only interruption walkthrough](experiments/webhook-failure/INSPECTING_INTERRUPTION.md) demonstrates why a missing receipt does not prove a missing side effect. A [read-only reconciliation planner](experiments/webhook-failure/RECONCILIATION_PLAN.md) now records explicit evidence/decisions and a state fingerprint while leaving reservations intact; applying recovery remains pending. The [plan export CLI](experiments/webhook-failure/EXPORTING_RECONCILIATION_PLANS.md) now saves complete evidence/fingerprint artifacts to new JSON paths without overwriting existing files. It is not yet a separately delivered repository.

Before standalone delivery, the [candidate export verifier](docs/delivery/WEBHOOK_EXPORT.md) tests the complete webhook lab outside this checkout with its own license, quickstart and CI. This is preparation; the separate repository remains pending.

These are new portfolio demonstrations using synthetic data. [Full repository index](docs/PROJECTS.md) · [Development roadmap](docs/ROADMAP.md) · [Source and contribution policy](CONTRIBUTING.md) · [Community contributions](docs/COMMUNITY.md)

## Selected client engagements

| Engagement | My work | Reference |
| --- | --- | --- |
| Unreal Engine C++ Feature Implementations | Scoped additions to an existing Unreal Engine codebase | [Case study](docs/case-studies/unreal-engine-cpp.md) |
| Advanced MT5 Trading EA | Trading automation engagement using MetaTrader 5 | [Case study](docs/case-studies/mt5-trading-automation.md) |
| AI Strategy for LMS | Generative AI roadmap and architecture consulting | [Case study](docs/case-studies/lms-ai-strategy.md) |

These case studies document client engagements. They are separate from runnable software repositories; client source code is not included here.

## Client feedback

My [Freelancer profile](https://www.freelancer.com/u/efanntyo) shows a 4.9/5 rating across 28 reviews and 8 recommendations, with Preferred Freelancer and Verified by Freelancer badges. Figures checked on 29 November 2026.

## Education and research

- Bachelor of Electrical Engineering, Universitas Pelita Harapan, 2019-2022.
- Diploma III in Electrical Engineering, Politeknik Gajah Tunggal, 2014-2017.
- Research experience includes masked-face recognition using SSD/ResNet, CNN-based attendance and neural networks for industrial training software.

## Contact

- [LinkedIn](https://www.linkedin.com/in/efanntyo)
- [Freelancer](https://www.freelancer.com/u/efanntyo)
- Email: efantyo@gmail.com
