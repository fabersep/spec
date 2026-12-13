# `faber-extract-features` — Brownfield Feature Extraction

Document an existing codebase's user-facing or core domain capabilities as draft `prd.md` and `acceptance_criteria.md` pairs with an index at `docs/features/README.md`. Request a refresh to reconcile existing specs with current implementation evidence.

- **Invocation:** Use when bringing an existing (brownfield) repository into FaberSEP's spec-driven standard.
- **Prerequisites:** None. Works best after `faber-init-arch` and `faber-init-master-prd`, and uses [FaberSEP Atlas](https://github.com/fabersep/atlas) MCP (`map`, `hubs`) automatically if connected.

---

## How to Use It (Examples: Simple → Detailed)

### Level 1 — Simplest (Full Repository Extraction)

Discovers cohesive capabilities across the repository and documents those without an existing spec. A small repository can yield one feature.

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

### Refreshing Existing Specs

> *"Run `faber-extract-features` to refresh `docs/features/02-folder-inventory/` against the current implementation."*

The skill edits the existing pair and keeps its identities, section order, approval history and human notes. Implementation gaps retain the intended behavior and identify what the current code does. Changed `verified` or `stale` docs move to `in_review` on a substantive refresh. Minor wording or date corrections preserve status.

## How the Flow Works

1. Checks the scope, implementation evidence and documentation rules. New specs need both templates. The skill checks `docs/templates/` before using the bundled or installed templates. A refresh needs both existing docs for each selected feature. A missing or unreadable required input stops writes.
2. Inspects the relevant public entry points, source, configuration and tests. It uses Master PRD scope and architecture where available and falls back to direct file inspection without Atlas.
3. For new features, continues numbering from the highest number in the index or existing folders. If it finds more than six new slices or unclear boundaries, it presents the numbered scope for confirmation unless the request explicitly asks for unattended extraction.
4. Checks each saved pair for stable IDs, FR-to-AC links, atomic outcomes and evidence before updating its index row. If interrupted, resume with the folders listed under `pending-recheck`.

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
