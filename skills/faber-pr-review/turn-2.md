Second turn: look at the same change again from the angles below. First pick the ones that fit this change and skip the others. Do not read files again that you already know.

- [standalone] Try your suspicions with small examples in the built copy.

1. Privacy and permission: which data is newly read, stored or shown? What can a value from outside reach, and what can it do in whose name?
2. Ordinary but special input: were other valid spellings of the same thing, special names and combinations tried?
3. Honesty of the answer: is a result cut or dropped without a word? Does an answer claim more than its evidence shows?
4. Order and state: if B is done after A, does the result of A still hold? What is left when the work stops halfway, runs twice, or runs in two places at once?
5. Regression: what worked on the base and no longer does, or works differently?
6. Growth and tests: what happens to time, memory and cost with ten times the data? Which important behavior would no test catch if it broke?

Then list the changed functions that you have not tried yet and go through them one by one: what does each assume about its input, its surroundings and the programs it calls, and which assumption can fail?

This turn is a review of its own, not a short addition. End your list with `## Tried`: one line per angle and per function with what you tried and what it showed.

Write only new defects, in the same form as before (one `### ` line each). When an earlier finding turned out to be wrong, add a line `WRONG: <number> <why>`.
