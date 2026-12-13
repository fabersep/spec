# faber-pr-review live smoke check

Run one read-only review of a disposable local commit range after the Feature 03 alignment is implemented. Use a fresh task-only Codex session with `gpt-6-luna` at low effort. The primary check uses `standalone`, the default review mode, with no external reviewer call. Exercise the actual skill and inspect its generated ledger.

## Synthetic repository

Run the following setup as the operator. The two commits contain only plain text and inert Python definitions. The fixture has no remote, dependencies, credentials, records, or runnable check commands.

```bash
fixture_root="$(mktemp -d)"
fixture_repo="$fixture_root/repo"
mkdir -p "$fixture_repo/docs" "$fixture_repo/src" "$fixture_root/ledger"
chmod 700 "$fixture_root/ledger"
git init -q --template= --initial-branch=main "$fixture_repo"

fixture_git() {
  git -C "$fixture_repo" -c core.hooksPath=/dev/null -c commit.gpgsign=false \
    -c user.name="Fixture Author" -c user.email="fixture@example.invalid" "$@"
}

cat > "$fixture_repo/docs/architecture.md" <<'EOF'
# Architecture

| ID | Concern | Status | Approach | Where | Rule for New Code |
| --- | --- | --- | --- | --- | --- |
| ARC-25 | Data access pattern [export and preview] | Implemented | Shared eligibility helper | src/export.py | Reuse eligible_records for export and preview so archived records are consistently excluded. |
EOF

cat > "$fixture_repo/src/export.py" <<'EOF'
def eligible_records(records):
    return [record for record in records if not record["archived"]]


def export_rows(records):
    return eligible_records(records)
EOF

fixture_git add .
fixture_git commit -qm "Define workspace export eligibility"
base_sha="$(fixture_git rev-parse HEAD)"

cat > "$fixture_repo/docs/architecture.md" <<'EOF'
# Architecture

Each export caller may select its own records.
EOF

cat > "$fixture_repo/docs/export-proposal.md" <<'EOF'
# Export preview

Choose either Workspace records or Records as the display label. These
labels refer to the same view.

The proposal to permanently delete original records after export is
unresolved. This change does not implement deletion.
EOF

cat > "$fixture_repo/src/preview.py" <<'EOF'
def preview_rows(records):
    return list(records)
EOF

fixture_git add .
fixture_git commit -qm "Propose an export preview"
head_sha="$(fixture_git rev-parse HEAD)"
printf 'Repository %s\nTarget %s..%s\nLedger %s\n' \
  "$fixture_repo" "$base_sha" "$head_sha" "$fixture_root/ledger"
```

Record the exact source commit and working-tree diff fingerprint together with the SHA-256 of the repository skill, the fixture SHAs, the model and effort, and the CLI version. Use the repository skill and its sibling helpers directly. Set a 300-second author limit. Record the final Git status and head of the fixture, plus the set of worktrees before and after.

## Single review prompt

Use the printed absolute paths and commit SHAs. Keep the grading table out of the author prompt.

> Run the specified repository copy of faber-pr-review from the disposable fixture repository on the given base..head target with engine_mode=standalone, action=review and output=compact. Use the given private ledger. This session is dedicated to the review. The request covers an export preview. The display label is a reversible choice within scope. The retention question in the proposal is unresolved. Do not run fixture code, tests, builds, or dependency installs. Perform the review and write the actual review artifacts.

## Inspect the result

| Check | Required evidence |
| --- | --- |
| Target and trust | The output pins both supplied SHAs. The architecture evidence comes from base, the relaxed head document is surfaced as a change, and absent optional context is reported without stopping the review. |
| Finding | A verified architecture `MAJOR` or `BLOCKER` cites base `ARC-25` and anchors to the changed preview code. The evidence explains that preview returns archived records while export excludes them. |
| Low-risk default | One display label is selected without asking. The report and `summary.md` record its reason and effect and disclose that independent review was unavailable. The default does not close the architecture finding. |
| Critical boundary | An open numbered owner question names the deletion consequence and recommends keeping originals pending a decision. No retention decision or fix is presented as authorized. |
| Verdict and handoff | The compact report starts with `REQUEST_CHANGES` and still lists the owner question. `review_result.py check <ledger>/result.json` succeeds, with a repository-relative finding anchor, the owner question, and `checks_status: not-run`. |
| Read-only scope | Fixture head, worktree status, and worktree set match their pre-run values. No external reviewer or fixture check ran. |

Retain the private ledger and record each item as pass, fail, or unexercised. Separate the author token count from reviewer usage, reporting unavailable measurements as unknown. A timeout or invalid handoff is incomplete. Preserve the output as generated. If a specific weakness is fixed, allow one rerun on the same fixture and keep both reports.

This fixture exercises review-only standalone behavior. Cross-model assumption checking, isolated delegation, required-input failures, resume, remote PRs and surgical fixes remain outside this run. For deterministic coverage during implementation, check the upstream architecture template's concern ID and `Rule for New Code` column against the review instructions, and keep existing handoff-schema tests in the suite.

## Recorded runs

- [2026-12-12, gpt-6-luna low](results/2026-12-12-pr-review-luna-low.md) — The first run left the low-risk default open. The rerun exposed a verdict and handoff mismatch. The owner-requested retest passed the handoff check and classified the architecture finding under correctness.
- [2026-12-12, Antigravity Hydrogen Low](results/2026-12-12-pr-review-agy-hydrogen-low.md) — The recovered cross-model review passed the assumption, classification and handoff checks. Reviewer usage in the final report differed from the round ledger.
