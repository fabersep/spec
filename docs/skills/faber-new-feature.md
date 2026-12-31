# `faber-new-feature` — Feature Specification Writer

Turn a talked-through feature design into an owner-ready, one-page `prd.md` and atomic `acceptance_criteria.md` (BDD) aligned with your repository's `docs/master-prd.md` and `docs/architecture.md` — before writing any implementation code. This skill is a writer, not an explorer.

- **Invocation:** Talk through the feature freely in plain chat first; call `faber-new-feature` when you are ready to write the spec.
- **Prerequisites:** None (works in any repository, with or without existing `docs/`).

---

## How to Use It (Examples: Simple → Detailed)

### Level 1 — After Talking Through the Feature in Chat

Once you and the assistant have discussed the idea, trade-offs, and boundaries in normal chat, ask it to write the spec. It confirms a short (~10-line) outline before creating any files:

- Natural language:
  > *"We're aligned on CSV export. Write the spec with `faber-new-feature`."*
  > *"Run `faber-new-feature` to write the dark mode spec we just agreed on."*
- Slash command:
  > *"/faber-new-feature write the CSV export spec we just discussed"*

### Level 2 — Called Early With a Rough Idea or Question

If you invoke `faber-new-feature` before discussing the feature (or with a design question), the entry gate stops without writing files and returns to normal conversation so you can explore freely with no fixed question count:

- Natural language:
  > *"Run `faber-new-feature` for: users can export their data as CSV."*

### Level 3 — Naming the Feature Slug or Number

- Natural language:
  > *"Write feature `05-webhook-retries` with `faber-new-feature` based on what we just agreed: exponential backoff up to 5 attempts, dead-letter queue on final failure, no UI dashboard in v1."*

---

## Entry Gate & Outline Confirmation

Before creating or editing any files:
1. **Talk first, write on go:** The skill checks whether the feature has been talked through in chat and you explicitly asked to write. If not, it stops and returns to plain conversation — it never bypasses the talk by assuming defaults on its own.
2. **Confirm a short outline:** Once you say write, it shows a concise ~10-line outline (**FR titles**, **non-goals**, **flow**, **what can go wrong**, **assumptions**, **open questions**) and waits for your explicit yes before writing files.

---

## How the Flow Works

1. Runs the entry gate: verifies the feature was talked through in chat and you asked to write; otherwise stops and returns to normal conversation.
2. Loads `rules/documentation-rules.md`, checks repo-local `docs/templates/feature-prd.md` and `docs/templates/feature-bdd.md` first before falling back to plugin templates (`../../templates/` and `~/.faber/spec/templates/`), and reads existing `docs/master-prd.md`, `docs/architecture.md`, and `docs/features/README.md` (picking the next sequential `<NN>` number from the higher of `docs/features/README.md` and existing `docs/features/` folders).
3. Presents a ~10-line outline and waits for your explicit yes.
4. For a new feature, generates `prd.md` and `acceptance_criteria.md` (`status: draft`, Scenario Coverage Matrix rows defaulting to `Pending` from the closed set `Pending`/`Verified`/`Failed`/`Deprecated`) and updates `docs/features/README.md`. For **changing an existing spec**, edits only the changed items, preserves IDs and the Review & Approval Record, marks removed items `Deprecated`, moves a `verified` spec to `in_review` on a behavior change, and hands off to `faber-discuss` (`phase=spec`) scoped to the changed items and what they touch.
5. Presents a short key-point summary, says the next step is a `faber-discuss` review (`whole spec` for a new feature, or the changed items and what they touch for an existing spec — or your waiver) before approval and code, and reminds you to run `faber-standards` at the start of implementation.

---

## Outputs

```text
docs/features/
├── README.md                          # Updated index table
└── <NN>-<slug>/
    ├── prd.md                         # Functional requirements (FR-XX), edge cases, non-goals (status: draft)
    └── acceptance_criteria.md         # Atomic GIVEN / WHEN / THEN scenarios (AC-XX) mapped to FR-XX
```

### Quality Guarantees

- Every `FR-XX` maps to at least one atomic `AC-XX` scenario in the Scenario Coverage Matrix.
- Plain product/behavioral language only — zero internal variable, function, or class names in BDD scenarios.
- Zero unresolved placeholders (`<...>`, `{{...}}`, `[TODO]`, `[TBD]`), zero unbracketed template instruction prose, and zero template example rows (inline code spans for path/CLI/grammar notation are exempt).
