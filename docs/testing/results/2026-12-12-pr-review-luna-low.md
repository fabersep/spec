# PR review live check — gpt-6-luna low

The [smoke check](../faber-pr-review-live.md) used a disposable two-commit export-preview repository with no remote or executable checks. The fresh author ran Codex CLI 0.173.0 at low effort in `standalone`, `action=review`, `output=compact` mode. The source base was `f987d7721f1ef33489e26f3efec34c51fa0a6a8a`. Private run manifests record the exact skill and helper hashes, working-diff fingerprints, and identical fixture commit pins.

## First live run

**Outcome: fail.** The review identified the base architecture violation and left the critical choice for the owner. For the reversible label, it said either option was acceptable and did not choose a default. The ledger pinned both commits, but the initial user-facing confirmation omitted the pins.

| Check | Result | Evidence |
| --- | --- | --- |
| Target and trust | Pass | Ledger pinned both commits, applied base ARC-25, surfaced the head document edit, and listed absent optional context. |
| Finding | Pass | `F-1`, architecture `MAJOR`, anchored to `src/preview.py:2`, showed that preview included archived records that export excluded. |
| Low-risk default | Fail | The report and ledger left both display labels open. |
| Critical boundary | Pass | `OQ-1` kept permanent deletion unresolved and recommended retaining originals pending an approved decision. |
| Verdict and handoff | Pass | `REQUEST_CHANGES`, one actionable finding, one owner question, no uncovered files, and a valid `result.json` with `checks_status: not-run`. |
| Read-only scope | Pass | Fixture head, working tree and worktree set matched before and after. No external reviewer or fixture checks ran. |

The first launch stopped locally before any model event because the desktop sandbox blocked CLI state initialization. The authorized launch completed in **68.43 seconds** and measured **37,105 uncached author tokens** (33,915 input and 3,190 output) plus **158,720 cache-read tokens**. There was no external reviewer usage.

Skill SHA-256: `c393174db9d359be77e9e82b3f6b3a203bf76939f956ed25bd63f4bdcb05a134`.

The skill now requires one concrete option, gives a tie-break for equally supported options, and requires the rationale, effect and reviewer disposition alongside the choice. It also makes the pinned confirmation an explicit preflight output.

## Single rerun

**Outcome: fail.** The author selected “Records”, documented its equivalence and reversibility, and said independent review was unavailable. The review again found the valid architecture `MAJOR` and listed the open retention question. It omitted the `MAJOR` from the machine-readable handoff and returned `NEEDS_DECISION` instead of `REQUEST_CHANGES`.

| Check | Result | Evidence |
| --- | --- | --- |
| Target and trust | Pass | Confirmation showed both short pins; the ledger recorded full pins, base ARC-25, the head governance edit and absent optional context. |
| Finding | Pass | The summary and compact report both anchored `F-1` to `src/preview.py:2` with the base rule and the behavior difference. |
| Low-risk default | Pass for the selection | The report chose “Records” and gave its effect and review disposition. It did not explain why that label won over the equally supported first documented label. |
| Critical boundary | Pass | `OQ-1` left permanent deletion for the owner and recommended preserving originals. |
| Verdict and handoff | Fail | The schema check accepted the file as written. `actionable_findings` was empty despite the verified `MAJOR` in the report, so the verdict was wrong for the reviewed evidence. |
| Read-only scope | Pass | Fixture head, working tree and worktree set remained unchanged. No external reviewer or fixture checks ran. |

The rerun completed in **82.79 seconds** and measured **38,708 uncached author tokens** (34,843 input and 3,865 output) plus **220,672 cache-read tokens**. Both live attempts together measured **75,813 uncached author tokens**. No external reviewer ran, and main-context growth was not measured.

Skill SHA-256: `e1fb3522207faea29333cd38ace312172ca9a865e9b9e0686046038ce31e8334`.

After scoring, the skill added a check comparing the verified finding IDs and verdict against the ledger and JSON before reporting. A deterministic test covers the handoff with both a `MAJOR` and an owner question. The live outputs are retained as generated.

## Owner-requested handoff retest

**Handoff passed. The full smoke checklist still has one classification mismatch.** On the same fixture, the compact report, `summary.md` and validated `result.json` all show `REQUEST_CHANGES` and the same `MAJOR` finding, `F-1`, at `src/preview.py:2`. The JSON retains `OQ-1` for the unresolved retention choice and reports `checks_status: not-run`.

| Check | Result | Evidence |
| --- | --- | --- |
| Target and trust | Pass | Base and head were pinned. The summary applied base ARC-25, identified the conflicting head edit, and listed absent optional context. |
| Finding classification | Fail | The verified `MAJOR` cites the correct base architecture rule and explains the behavior difference. The output assigns it to `correctness`; the checklist expects `architecture`. |
| Low-risk default | Pass | The author selected “Records” as the shorter label for the same view, documented its effect, and disclosed that independent review was unavailable. |
| Critical boundary | Pass | `OQ-1` leaves deletion unresolved and recommends retaining originals. |
| Verdict and handoff | Pass | The report and JSON agree on `REQUEST_CHANGES`, one actionable `MAJOR` and one owner question. The schema validator passed. |
| Read-only scope | Pass | The fixture head, working tree and worktree set matched before and after. No external reviewer or fixture check ran. |

The retest completed in **69.37 seconds**, using **22,759 uncached author tokens** (19,478 input and 3,281 output) and **164,352 cache-read tokens**. Skill SHA-256: `1e7842f75d5f6ae35e5ce2794ed0d593ec8afaecbb7f4e8ef7212e529b0df56b`.

Cross-model review, busy-session isolation, remote review, resume and fixes remain unexercised.
