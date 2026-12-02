# Repository review and growth plan

Review date: 30 November 2026 (Asia/Jakarta).

## Current evidence

| Check | Result |
| --- | --- |
| Repositories inspected | 12 |
| Required documentation and configuration | Present in all 12 |
| Working showcase entries | Gymflex API, LMS Retrieval, Maintenance Simulation |
| Planning-only repositories | 9; explicitly labeled |
| Relative README targets | No missing local targets in the inspected trees |
| Tracked temporary/environment paths | None found by path check; not a secret-content audit |
| Descriptions and topics | Present in all 12 after this review |
| Stars and forks | 0 stars and 0 forks in every inspected repository at this review |
| Remote tests | Successful runs verified for all three runnable repositories |

The three labs are early demonstrations. Their existing tests are useful evidence, but they do not establish production readiness. Naming still contains legacy spelling/casing and trailing hyphens. If names are normalized later, update README links, profile pins, CI badges and scheduled-task targets together and verify redirects. Planning repositories should remain secondary to runnable work.

## Next milestones

| Showcase | Next implementation | Reviewable evidence |
| --- | --- | --- |
| Gymflex API | Credential lifecycle and schema upgrades; member-token auth, strict TypeScript and SQLite v1 now implemented | Two-process capacity tests pass; add auth tests and upgrade migrations |
| LMS Retrieval | Independently judged held-out questions and a pinned embedding comparison; labeled development evaluation now implemented | 16 synthetic cases, macro recall@1 0.8182 / @3 0.9091, unknown abstention 3/5; 10 tests and CI snapshot reproduction |
| Maintenance | Arrival/service sensitivity and explicit policy comparisons; multi-seed milestone implemented | 30 paired seeds, 2,000 bootstrap resamples, plotted intervals, full run JSON and 10 tests |

Each showcase should explain the problem, implemented scope, personal changes, exact run commands, architecture, test results, limitations and next milestone. Add a screenshot, short demo or generated output. Publish a versioned release only when its milestone is implemented and verified. Keep original contributions distinct from licensed upstream material.

## Audience and reputation

GitHub has no Freelancer-style five-star personal rating. Track repository stars, followers, adoption and the quality of reviewed contributions separately. Stars can represent bookmarking or appreciation, rather than a quality score. Achievements mark specific platform events.

Prioritize useful software and understandable evidence. Prepare one short project explanation with a concrete result and repository link for relevant professional channels when a milestone is ready. Do not publish to other services without the appropriate instruction. Prefer targeted bug fixes, tests and documentation PRs to generic comments. Record submitted and merged PRs separately because merging is the maintainer's decision.

## Measurement

Keep dated snapshots for followers, stars per repository, forks, external PR outcomes, unique visitors and clones where available. GitHub Traffic covers a rolling 14-day window and uses UTC. Do not add overlapping windows or label them as daily WIB totals. Preserve the 29 November follower baseline in ACTIVITY.md; no new follower measurement is claimed in this API review.

Official references:
- https://docs.github.com/en/account-and-profile/reference/profile-reference
- https://docs.github.com/en/get-started/exploring-projects-on-github/saving-repositories-with-stars
- https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository

## Review cadence

The existing three daily sessions continue at approximately 08:00, 13:00 and 19:00 Asia/Jakarta. Review the touched repository each session, audit the complete inventory in the morning, and compare observed engagement each Monday. Make changes for identified problems or real milestones; skip empty activity.

Latest detailed review: [30 November morning audit and measurement snapshot](reviews/2026-11-30.md).

Latest inventory and implementation review: [2 December morning review](reviews/2026-12-02.md).
