# Decision Summary, Record and Rules

Shared by `faber-discuss`, `faber-pr-review`, `faber-pr-review-and-fix` and `faber-new-feature`. The owner often decides on a subject outside their expertise and reads the summary, not the spec. Write for that reader.

## 1. What goes where

- **Owner decisions first:** only what needs the owner's answer (money, scope, data, security, or an explicit request to decide). A small, reversible choice is not asked only because a user can see its effect.
- **Settled decisions after them:** one line each, with any effect a user would notice. More than about ten go into a separate table; give their number and the visible ones.
- **Limits the agent chose:** one line for each rule or non-goal you added that limits what a user gets.
- Put a decision the models disagree on first in its group. At a later pause show only what is new or changed.

## 2. One owner decision (about 100 words, in the owner's language)

- **What happens:** the result, not the technique, written so that it can be checked later.
- **What it is:** any technical term, explained in a few words.
- **Effect on you:** also the worst likely result in plain words, and how likely it is or that this is not known.
- **Rejected options:** each with its reason, or "no real alternative".
- **Can it be changed later:** and at what cost.
- **Views:** each model by name: agreed, agreed after a change, disagreed, or no view given. Silence is "no view given". Date a view from an earlier discussion, and leave it out when the decision has changed since.
- **Basis:** tested, official documentation, seen in the code, or model view only. Name the source instead of explaining at length; look up what can be checked. Warn plainly when a hard-to-reverse decision rests on model views only.
- **Recommendation:** and how sure you are: sure, mostly sure or undecided. For the last two, say what would change it. Never a percentage.

Leave out a line that adds nothing, except a missing alternative or view. When a decision is hard to reverse and an unknown priority of the owner could change your recommendation, ask for that priority in one short question before you show the recommendation; one question covers every such decision of the pause.

## 3. Record: save, then show

`<log>` is `discuss_log.py` in `../faber-discuss/` (fallback: `~/.faber/spec/skills/faber-discuss/`).

1. Before showing, save each decision with the text on standard input, then show the text it prints, unchanged (secrets are masked): `python3 <log> decision <ledger> --text - --feature <feature> [--about FR-n|F-n|OQ-n] [--settled] [--replaces D-n]`. In a discussion, use `--settled` for a decision that needs no answer. In a review, only the owner settles one: `--settled --answer C-n` names their recorded answer, and a choice of your own is `--assumption`. Use `--replaces` when the text changed.
2. Save the owner's answer before acting, naming every decision it covers: `python3 <log> comment <ledger> --text - --answers D-n [--answers D-m]`. "Yes to all" covers the questions of the last summary only. When it is unclear what an answer covers, or whether the owner saw the latest text, show that text and ask again; only the work that depends on it waits.
3. An answer to a decision never approves the spec, a code change or an external action. Ask for those as questions of their own.
4. On `continue`, `check-records` lists the waiting decisions. Show each one again when it still applies, otherwise end it with `decision-close <ledger> D-n --why "<reason>"`.
5. When saving fails, say so. Dependent work waits until the owner tells you to go on without the record.

**When a problem appears later** and a recorded decision caused it, or the owner asks where it came from: find the decision by feature or requirement ID in the project's ledgers, then run `decision-outcome <ledger> D-n --problem "<what went wrong>" --evidence "<proof>" --missed-at <step>`. Steps (repeatable): `models-missed`, `summary-left-out` (raised but not shown, or understated), `shown-accepted`, `not-knowable`, `implementation-departed`, `unknown`. Without evidence it is `unknown`. Do not search old ledgers in a routine review.

## 4. Rules can be questioned

A spec gives direction; it is not a law, and a model wrote many of its limits.

- Keep the source of each decision, rule and non-goal: the owner stated it, a document holds it, or the agent chose it. Approving a spec does not turn the agent's choices into the owner's words. In a PRD, mark what the owner stated with `(owner)`. Without marks the source is unknown; do not guess it.
- Question any of them, the owner's own statement included, when evidence shows a contradiction, a mistake or harm: say what seems wrong, show the evidence, suggest an alternative. Do not agree to please, and do not object without a reason. After the owner's answer, raise it again only with new evidence.
- Never close a finding by pointing at a limit the agent chose. When the finding shows a new effect, compare that limit again as a decision.
- **Questioning is not permission.** Follow a rule until it is changed. An approved rule changes only through the usual review and approval, whoever wrote it. You may change alone only a low-risk, reversible assumption in a text that is not approved yet.
- Do not propose a rejected option again; report its record and the new evidence, and wait until the owner reopens the decision.
