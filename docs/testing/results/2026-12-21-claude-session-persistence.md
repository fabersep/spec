# Claude Code session persistence under Codex workspace-write

## Result

Claude Code can return a successful print-mode reply, usage counters, and a session ID even when it cannot write the transcript. Discuss currently accepts the reply, saves a tail of stderr in the round JSON, and leaves the session ID available for the next round. In this case the reply is valid review evidence and the session is unavailable for resume.

An empty, private, writable `CLAUDE_CONFIG_DIR` relocated the projects directory but did not inherit the existing macOS Claude.ai login. Use that configuration for warm resume only if the CLI already authenticates there through a supported method and can persist its transcript across rounds. Check only the login state from `claude auth status`. Its JSON can contain account details. [Claude Code settings](https://code.claude.com/docs/en/settings) · [CLI reference](https://code.claude.com/docs/en/cli-reference)

## Verified warm resume

Keep the default Claude configuration and add write access to the Claude projects directory in a dedicated Codex permissions profile that extends `:workspace`. Enable network access for the reviewer as in the original sandbox. Choose this profile for local review sessions that need Claude resume. The existing read-only reviewer flags still apply. [Codex permission profiles](https://learn.chatgpt.com/docs/permissions) · [Desktop permission selection](https://learn.chatgpt.com/docs/sandboxing)

In a separate two-turn check with the same Claude version and model, the first call wrote a nonempty transcript. The second call used `--resume` with the first ID, returned the same ID, and recalled a synthetic code supplied only in the first turn. Neither call emitted a transcript-save warning. Claude reported 16,950 cache-creation input tokens in turn one and 17,599 cache-read input tokens in turn two. These are provider counters for the synthetic test. Cache hits for later reviews depend on the actual prompt and cache lifetime.

## Two-turn fallback check

Ran Claude Code 2.1.353 on macOS in the Codex workspace-write sandbox with its existing Claude.ai login. Used a temporary project, a synthetic finding, Haiku at low effort, print-mode JSON, plan mode, and no tools or project settings. The separate authentication preflight used the same temporary project and compared the default profile with an empty writable profile. No credentials were copied and the sandbox permissions stayed the same.

| Step | Invocation | Observed |
| --- | --- | --- |
| Authentication preflight | `claude auth status` with the default profile, then with a private writable `CLAUDE_CONFIG_DIR` | Default profile logged in. Empty profile reported logged out. Its projects directory pointed into the new profile. |
| Turn 1 | Fresh print-mode session with persistence enabled | Exit 0, one finding, usage counters, and a session ID. Stderr reported a failed transcript save with `EPERM`. The default projects directory contained no transcript for that ID. |
| Turn 2 | Fresh print-mode session with `--no-session-persistence`. Sent the finding and decision to cap retries at three, with no transcript or prior session ID. | Exit 0, a different session ID, usage counters, and `F-1 RESOLVED`. No transcript-save warning. |

The existing Discuss parser and reporter accepted the captured output from both calls. The second turn exercised the fresh-session fallback. An earlier review had already shown that resuming after the transcript-save failure returns “No conversation found”, so this check skipped the failed resume call. Warm resume with an isolated authenticated profile was outside the verified result. [Claude Code session storage and resume](https://code.claude.com/docs/en/sessions)

## Proposed Discuss runner behavior when persistence fails

1. On a valid Claude reply, inspect the full captured stderr before truncation. Recognize the transcript-save warning specifically, including the observed permission error. A generic permission error can come from elsewhere, and absence of this warning alone does not establish resumability.
2. Preserve the reply, provider usage, and session ID in the ledger. Record a separate non-resumable state for the ID and surface it before the next launch, including after checkpoint continuation. For a run explicitly using `--no-session-persistence`, record the same state from the launch configuration.
3. When a review depends on warm resume, surface the permissions failure before dispatching another round so the operator can correct the review environment. If a fresh session is acceptable, omit `--conversation` and send a cold packet with the relevant findings, rulings, and any excerpts required for review. Keep the usual round tag, budget check, and review permissions. Use `--no-session-persistence` only for an intentionally fresh print-mode run.

The permissions profile enables warm resume without changes to the runner. The behavior above is a proposed runner change, separate from the verified permission fix. A reserved estimate for a failed resume represents budget held when usage is unknown. Provider-reported usage is tracked separately.
