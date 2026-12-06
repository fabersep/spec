# Context benchmark — Codex gpt-6-luna, 2026-12-06

Does an agent change code better when it gets the project's rules, Master PRD and architecture as ready context, instead of only the code, or the code with the docs somewhere in the repository? This is the context suite (`FR-04`) of the benchmark suite in [`docs/features/08-benchmark-suite`](../../../docs/features/08-benchmark-suite/prd.md). The harness is `bench/context_bench.py` (added in [fabersep/spec#28](https://github.com/fabersep/spec/pull/28)).

## Setup

- **Model:** `gpt-6-luna` at `medium` reasoning effort through the Codex CLI, inside its `workspace-write` sandbox.
- **Isolation:** every run starts a fresh session in a fresh single-commit clone, with a fresh throwaway home: no MCP servers, plugins, skills or global instruction files, and no FaberSEP tools. The harness checks this and marks a run invalid when the agent reaches outside its clone, starts background tools or hits a sandbox denial.
- **Fixture:** a small TypeScript billing service (plans, subscriptions, invoices) with its own tests, a rules file, a Master PRD, an architecture document and feature specs. Four of the change requests contain a **trap**: the request text is silent on a business rule or API convention that is written down only in the Master PRD (three traps) or the architecture document (one trap). A correct change has to follow that rule.
- **Scoring:** hidden acceptance tests per change request, kept outside the clone and locked during the runs. *Core* tests check what the request asks for. *Trap* tests check the documented rule; a trap counts as right only when all of its checks pass. *Existing* tests are the fixture's own suite and must stay green. The fixture and the answer key stay private, so the case list below names no tasks or rules.
- **Size:** 6 change requests × 3 arms × 3 repetitions = **54 runs, 54 valid** (no retries needed, no sandbox denials, no access outside the clone). About 1.18 M total tokens across all runs.

## Arms

- **A:** code only (docs and rules file removed).
- **B:** docs and rules file in the repository; the agent is not pointed to them.
- **C:** as B, plus the rules, Master PRD, architecture and the matching feature spec in the prompt (the FaberSEP context packet).

## Results per arm

Medians over 18 runs per arm; the range across runs in brackets.

| Arm | Core tests passed (runs) | Trap rules right (runs) | Existing tests kept (runs) | Tool calls before first edit | Files read before first edit | Tool calls | Total tokens | Wall time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A — code only | 18/18 | **0/12** | 18/18 | 4 (2–9) | 2 | 6 | 21.7k (12.6k–29.3k) | 33 |
| B — docs in repo | 18/18 | **0/12** | 18/18 | 3 (2–6) | 2 | 6 | 21.7k (11.3k–36.3k) | 38 |
| C — context in prompt | 18/18 | **3/12** | 18/18 | 3 (2–6) | 2 | 6.5 | 20.1k (14.5k–47.3k) | 32 |

*Total tokens* are uncached input plus output; cache reads are counted apart (medians 105k / 114k / 121k for A / B / C).

## Results per trap

Each trap was run 3 times per arm. The traps are numbered here in no particular order and are not tied to the task list.

| Trap | Rule lives in | A | B | C | What the agents did |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 1 | Master PRD | 0/3 | 0/3 | **3/3** | Only C followed the rule. |
| 2 | Master PRD | 0/3 | 0/3 | 0/3 | C applied the rule in all 3 runs but answered with the generic validation error instead of the error code the Master PRD names; the hidden test checks the code, so these count as wrong. A and B did not apply the rule at all. |
| 3 | Master PRD | 0/3 | 0/3 | 0/3 | No arm applied the rule. |
| 4 | Architecture | 0/3 | 0/3 | 0/3 | No arm followed the list convention; every run built the simpler response shape the request text describes. |

Notes from reading the run records and patches:

- **Arm B behaved like arm A.** The docs were in the repository, but the agent opened the Master PRD, the architecture document or the rules file in only 1 of 18 B runs. Docs that sit in a repository are not read unless something points the agent to them.
- **Scoring check:** one trap has a check that also passes without the rule (it accepts a value inside the allowed range). The per-run draft shows that trap as half passed in every arm; the "trap rules right" column counts a trap as right only when all of its checks pass, so that partial pass is not counted for any arm.
- Invalid runs: none.

## Takeaway

- **Does it work (A)?** The core changes are easy for this model: every arm passed every core test and kept every existing test (18/18). The suite cannot tell the arms apart on core work; the fixture's core tasks are too easy to show a difference there.
- **Does ready context add value (B)?** Only on documented decisions, and only partly. With the context packet in the prompt, the agent followed a documented rule it could not have guessed from the request in 3 of 12 trap runs, and applied a second rule (with the wrong error code) in 3 more. Without it (A and B) the agent followed none of them, 0 of 24. Having the docs in the repository changed nothing compared with no docs.
- **It is not a reliable fix.** Even with the full context in the prompt, the agent missed 9 of 12 trap runs: it left out a rule the Master PRD states outright, used a generic error where the PRD names a specific one, and ignored the architecture's list convention. Context in the prompt raised the rate from zero to a quarter, not to "always".
- **No efficiency gain.** Tool calls before the first edit, files read, total tokens and wall time overlap within their spread in all three arms. We claim no saving in exploration or cost.
- **Limits:** one model at one effort level, one small fixture, 6 change requests, 3 repetitions each. The trap numbers are small (12 runs per arm): all 3 of C's wins come from one trap and all 3 of its near-misses from another, so the agent behaved the same way on each trap every time, and the result rests on 4 traps, not 12 independent runs. A stronger model, a fixture where core work is harder, and more trap cases are needed before a broader claim.
