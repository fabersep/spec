# Review Questions (value, scale and problem families)

Shared by `faber-new-feature`, `faber-discuss`, `faber-pr-review` and `faber-pr-review-and-fix`. Use these questions to think, not to fill in a form: ask only what applies, skip the rest silently, and report nothing when there is no problem. An answer names a real case, a number or a file; "should be fine" is not an answer.

## 1. Value questions

Ask them for every feature. For a fix, question 4 of [finding-decisions.md](finding-decisions.md) covers them:

1. **Need:** When did this last get in the way, what should be possible afterwards, and what happens if we do nothing?
2. **Missing:** These are the goals, people and cases found so far. Something important is probably missing: what is it? "Nothing" is a good answer; never invent a gap.
3. **Limits:** What must be true for this to work, how do we know, and which limit is only our own choice?
4. **Options:** What are the options, including nothing, less, or removing something? What are the good and bad sides of each, and how likely are they? The bad sides include the other work it creates (code, tests, documents, support) and any recurring cost or upkeep (per call, per day, per release).

Show a short map before you ask what is missing: someone new to a subject cannot answer an open question about it. Look up what you can and answer it yourself. Ask the owner only about goals, priorities, acceptable harm and facts only they know, and nothing the conversation already answered.

## 2. Expected scale

Write the expected scale before asking about growth: today, and in about a year (for example "100 records today, 2,000 in a year; one user; 50 calls a day"). Ask every growth question at ten times the expected scale, not at an imagined one. A growth problem that appears only far beyond that is at most `MINOR`. If nobody knows the scale, state an assumption and mark it as one.

## 3. Problem families

Give each finding and each owner comment the one family that fits best. The rule IDs lead to detail in `faber-standards`.

| Family | Ask | Rules |
| :--- | :--- | :--- |
| `environment` | Which assumption about the user's real setup is wrong somewhere: folder layout, tool, platform, input, configuration? Which real project would break it? Was the assumption checked, or only repeated from the request? | `ERR-05`, `API-05` |
| `growth-cost` | How often does it run, and what does one run cost in time, money, memory or tokens? Multiply: frequency x size x unit cost. What does it cost at ten times the scale? Give numbers. | `DATA-01`, `DATA-02`, `DATA-03`, `DATA-05` |
| `interruption` | What is left behind if it stops halfway? What if it runs twice? Can it report success although a step failed? | `DATA-04`, `ERR-02`, `API-01` |
| `concurrency` | What if two users, tabs, processes or agents do this at the same moment? | `DATA-06`, `API-02` |
| `data-privacy` | Can data be lost, overwritten or leaked, also through logs, reports and commits? Can it be undone? | `SEC-01`, `SEC-05` |
| `permission-target` | Who may do this, and who checks it? Can it act on the wrong target, or before someone approved it? | `SEC-03`, `SEC-06`, `SEC-09` |
| `version` | What if the external service does not answer, or answers differently? What if an old client, file or record is still in use? | `ERR-03`, `API-04`, `DATA-07` |
| `definition` | Which state, term or case is undefined or contradicts another part? Which test would fail if this broke? | `TEST-02`, `TEST-07` |
| `logic` | Plain mistakes that fit no other family: a wrong condition, value or call. | `CODE-01` |
| `value` | The value questions above: not needed, too much, or too expensive for what it gives. | |

## 4. Hard cases that reviews often miss

Try each one that the change can meet:

- **Deleted input:** a removed file, record or function, not only a changed or new one.
- **Root below the repository top:** the project folder lies below the top level of its Git repository.
- **Fallback that reports success:** a read or lookup fails and the answer still says "nothing found" or "all is well".
- **Silent limit:** a cap or cut-off drops results without saying so.
- **Built-in names as keys:** input such as `constructor` or `__proto__` used as a key of a plain object or map.
- **Interrupted write:** the run stops between two writes; what does the next run believe?

## 5. Extra questions by platform

- **Mobile:** no connection, an old app version still installed, the app stopped in the background, a sync that ends halfway.
- **Web:** two open tabs, a slow network, the back button, a double click.
- **API and service:** the same request twice, a retry after a timeout whose first call did succeed, a sudden peak of callers, one very large customer.
- **CLI and tooling:** a folder inside another repository, a missing command, a default branch that is not `main`, a workspace with several packages.
- **AI tool or agent:** tokens per call and per session, the price of a failed call that runs again, a change that breaks the prompt cache, text from outside read as an instruction, a step the model skips.

## 6. Where they are used

| Step | Use | Result |
| :--- | :--- | :--- |
| Talking a feature through | Value questions, expected scale | A smaller or clearer feature; the scale in the PRD |
| Spec discussion | The families that apply, at the expected scale | Missing answers become requirements or acceptance criteria |
| Code review | Do the answers in the spec hold in the code? Which family did the spec miss? | Findings with a family |
| Accepting a fix | The five questions of `finding-decisions.md` | The smallest sufficient fix |
