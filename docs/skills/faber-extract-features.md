# `faber-extract-features` — Brownfield Feature Extraction

Scan an existing codebase to discover its discrete, user-facing or core domain capabilities and generate an evidence-grounded `prd.md` and `acceptance_criteria.md` (BDD) (`status: draft`) for each, plus a master index at `docs/features/README.md`.

- **Invocation:** Use when bringing an existing (brownfield) repository into FaberSEP's spec-driven standard.
- **Prerequisites:** None. Works best after `faber-init-arch` and `faber-init-master-prd`, and uses [FaberSEP Atlas](https://github.com/fabersep/atlas) MCP (`map`, `hubs`) automatically if connected.

---

## How to Use It (Examples: Simple → Detailed)

### Level 1 — Simplest (Full Repository Extraction)

Discovers 3–10 cohesive feature slices across the repository and generates specs for each without duplicating any already-documented `docs/features/` folders:

- Natural language:
  > *"Run `faber-extract-features`."*
  > *"Extract feature specs for this codebase using `faber-extract-features`."*
- Slash command:
  > *"/faber-extract-features"*

### Level 2 — Confirming the Feature List First

If you want to review the proposed feature slices before files are created:

- Natural language:
  > *"Run `faber-extract-features`, show me the proposed feature list first before writing files."*

### Level 3 — Scoping to Specific Subsystems or Adding Missing Features

- Natural language:
  > *"Run `faber-extract-features` only for the billing and authentication modules under `src/billing/` and `src/auth/`."*
  > *"Run `faber-extract-features` to extract any new capabilities not yet listed in `docs/features/README.md`."*

---

## How the Flow Works

1. Loads `rules/documentation-rules.md` and resolves the feature PRD and BDD templates (`docs/templates/` first if present, else `../../templates/` / `~/.faber/spec/templates/`).
2. Reads existing `docs/master-prd.md`, `docs/architecture.md`, `README.md`, and any existing `docs/features/` folders (never duplicates already-documented features).
3. Maps the codebase (via Atlas MCP `map` / `hubs` when available, or by inspecting source entry points and test suites) and groups capabilities into **3–10 cohesive feature slices** (ignoring trivial helper utilities or pure internal plumbing).
4. Continues `<NN>` numbering from the higher of `docs/features/README.md` entries and existing `docs/features/` folders without renumbering. If more than **6 new** slices are discovered or slice boundaries are ambiguous (and you did not explicitly ask for full unattended extraction), stops before writing feature folders to confirm the proposed numbered list with you first; otherwise proceeds directly.
5. Generates `<NN>-<slug>/prd.md` and `acceptance_criteria.md` for each feature, grounding every `FR-XX` in verified implemented behavior (marking planned/missing items explicitly as `Planned`), using the closed Scenario Coverage Matrix status set (`Pending` default, `Verified` only with a named test that covers the whole scenario, otherwise `Pending` with `partial: <test>`, `Failed` only on observed failure, `Deprecated`), takes each Target Release from evidence (`Shipped` or `—` otherwise), fills a Checked Concerns table, splits multi-outcome scenarios in a post-write self-check, and updates `docs/features/README.md`.

---

## Outputs

```text
docs/features/
├── README.md                          # Summary table linking every feature, status, and 1-line summary
├── 01-<feature-slug>/
│   ├── prd.md                         # Verified functional requirements (FR-XX)
│   └── acceptance_criteria.md         # Atomic GIVEN / WHEN / THEN scenarios (AC-XX) mapped to FR-XX
└── 02-<feature-slug>/
    ├── prd.md
    └── acceptance_criteria.md
```

### Quality Guarantees

- Zero invented features — every `FR-XX` is verified against real code and tests.
- Zero internal variable, function, or class names in BDD scenarios.
- Every `FR-XX` maps to at least one `AC-XX` scenario.
