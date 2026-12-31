---
id: faber.skill-design-methodology
type: methodology
status: in_review
last_updated: 2026-12-30
---

# How We Design Skills

> **Purpose:** For people and agents who write skills in this repository. No skill loads or links to this page.

## 1. A skill is short and serves one purpose

Today's models know how to review, write and design. A skill adds only what a model cannot know or would not do by itself: our purpose, our formats, the order of the steps and the limits that protect the user.

This comes from measurement. A review skill of about 10,000 words found no more known defects than one of 419 words, or than the model alone ([trials](../bench/results/2026-12-30-pr-review-trials/SUMMARY.md)). The long one cost work in every change, because tests and documents repeated its sentences. [Single runs of the other skills](../bench/results/2026-12-30-short-skills/SUMMARY.md) point the same way.

**Limits, counted in words:**

- `SKILL.md`: about 500.
- Everything a normal run reads, with rules, templates and catalogs: about 2,500.
- A skill above a limit says why in its pull request. `faber-discuss` drives a script and `faber-init-arch` fills a large guide, so both are longer.

## 2. What belongs in a skill

- The goal, and who reads the result
- When to stop and ask the owner
- File names, headings and statuses that another skill or a person relies on
- Commands of our helpers, without repeating what they print
- Limits: what must not be changed, run, published or shown

## 3. What does not

- How to think, look for defects or write well
- The same rule in a second place; put it into `rules/` or the template
- A case that a capable model handles by itself
- Reasons, history and measurements; they belong in the PRD and in `bench/results/`
- A closing checklist that repeats the steps

## 4. Questions to ask while writing

Use them to think, not as a form:

- What does the reader decide first, and is it at the top?
- What happens when a file or tool is missing, or the run stops halfway?
- Is it still right for a very small and a very large project?
- Which choices belong to the owner? Money, data loss, access, security, outside settings and scope do.
- Can text from the repository or from another model act as an instruction? It must not.
- Can a script do the mechanical part? Then its messages explain it, and the skill does not.

## 5. Formats that skills share

A change to one of these needs a change in every skill that uses it, and a test.

| Written by | Format | Used by |
| :--- | :--- | :--- |
| `faber-init-arch` | `docs/architecture.md`: `Rule for New Code`, `ARC-XX`, `Explicit requirement`, `Scoped default`, `Local info` | `faber-new-feature`, `faber-standards`, `faber-pr-review` |
| `faber-init-arch` | `## Coding Standard Exceptions` with `Rule ID`, `Scope`, `Reason` | `faber-standards` |
| `faber-init-master-prd` | `docs/master-prd.md`: non-goals `NG-XX` and Checked Concerns | `faber-new-feature`, `faber-extract-features`, `faber-pr-review` |
| `faber-new-feature`, `faber-extract-features` | `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md` | `faber-discuss`, `faber-pr-review` |
| `faber-discuss` | A `discussion` row in the Review & Approval Record | The owner, before approval |

## 6. Adding a rule

1. See the problem in a real run. A rule for an imagined problem stays out.
2. Try the new text once in a fresh session with the same model, next to the old text on the same task.
3. Keep it only when the result is better. Look for a sentence to remove at the same time.
4. A shorter text wins when it does as well.

Compare only runs of the same setup, and say so when there was a single run.

## 7. Before the pull request

- A change in behavior passes the gate in [documentation-rules.md](../rules/documentation-rules.md): spec, discussion or waiver, approval, code.
- Tests check formats, commands, links and word limits. They do not check sentences.
- The skill ran once from start to end on a realistic project, and you looked at what it wrote.
- No personal data, private names, local paths or ticket numbers.
