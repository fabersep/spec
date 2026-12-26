---
id: project.flows
type: flows
status: draft # draft | in_review | verified | stale | deprecated
last_updated: YYYY-MM-DD
---

# <Project Name> — Flow Map

> **Purpose:** Shows the main flows from the user's words or action to a visible result, what each state means, and who makes each decision. It describes intended behavior; where the product behaves differently today, the owner is a gap. Requirements live in the feature PRDs, and the code that runs a flow is described in `docs/architecture.md`.

---

## 1. Who Decides

Every step and every move below has exactly one owner.

| Owner | Meaning |
| :--- | :--- |
| `code` | The software does it or refuses it on its own. Nobody has to remember it. |
| `prompt` | A text shown to the agent asks for it. Nothing forces it. Delete this row if no agent uses the product. |
| `agent` | The agent chooses, within the user's request. Delete this row if no agent uses the product. |
| `person` | A person decides or acts. Name the role when there is more than one, for example `person (admin)`. |
| `external` | A system outside this product does it, for example a payment provider. Delete this row if there is none. |
| `GAP-XX` | Nobody owns it yet, or it works differently today. Explained in section 5. |

---

## 2. States

> [One subsection for each thing whose state a user or an agent notices or acts on. Leave out temporary files, logs, caches and other states inside the code. Delete this section if nothing remains.]

### 2.1 <Thing, for example Order>

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> active: start
    active --> done: accept
```

> [The diagram is optional and shows the usual path only. The table is the source of truth.]

| State | Meaning | Enters when | Leaves when | Who moves it |
| :--- | :--- | :--- | :--- | :--- |
| `<state>` | [What is true while it is in this state] | [Event] | [Event, or "Final"] | [Who must act for it to enter this state] |

**Moves that must not happen**

| Move | Why not | Stopped by | What happens on an attempt |
| :--- | :--- | :--- | :--- |
| `<state>` → `<state>` | [Reason] | [`code`, `prompt` or `GAP-XX`] | [Refused with a message, or "Nothing stops it" for anything other than `code`] |

---

## 3. Flows

> [The flows people use most come first, then finding and repairing problems, and setup last. One subsection per flow, at most nine flows, usually three to six steps each. Start a new row only when the owner changes, or when a person or agent sees or decides something.]

### F-01: <Name, as a user would say it>

**Starts with:** [what the user says or does, or the event]. **Ends with:** [the visible result]. **Specs:** [links to the feature PRDs it passes through, or `None`].

| Step | Owner |
| :--- | :--- |
| [One action or decision, as one short sentence a newcomer understands] | [One owner] |

**If a step is forgotten or fails:** [At most two sentences: what the user notices and how the flow recovers.]

---

## 4. What the Agent Sees

> [Delete this section if no agent uses the product.]

| Text | When the agent sees it | Rules it carries |
| :--- | :--- | :--- |
| [Name of the text, and the file the user can open to see it, or the source file when it is generated] | [Moment] | [The flow and the rule in a few words, or "No rules"] |

---

## 5. Gaps

> [Only steps, moves or rules that nobody owns or that work differently today. A rule that section 4 lists has an owner. Other bugs, outdated documents and missing features belong in the issue tracker.]

| ID | What nobody owns | Effect today |
| :--- | :--- | :--- |
| `GAP-01` | [Step or move, with its flow or state] | [What goes wrong for the user] |
