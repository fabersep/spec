# Choose rules for a change

Start with the paths and contract. Combine relevant rows and include other directly affected rules. These are starting points. Check pack scope, runtime and exceptions first. An example or preferred technique alone cannot establish a violation.

| Task | Start with | Optional architecture hints |
| --- | --- | --- |
| [List, search, history, export](DATA-03.md) | DATA-03, DATA-02, SEC-03, SEC-07, API-03 (plus API-04, API-06 for published surfaces) | ARC-22, ARC-43–45 |
| New or changed write | DATA-04, DATA-06, API-01, SEC-09 | ARC-40 |
| Shared model, schema, public interface | DATA-07, API-04, API-06 | ARC-43–45 |
| [External call or integration](ERR-03.md) | ERR-03, API-01, API-02, API-05, ARCH-01 | ARC-34–35, ARC-40 |
| Upload or file access | SEC-04, SEC-06, SEC-08 | Check component storage policy |
| Login, reset or permission change | SEC-03, SEC-04, SEC-05, SEC-08 | Check identity and access rules |
| Failure, retry or diagnostics | ERR-02, ERR-03, ERR-04, ERR-07, SEC-05 | ARC-49–52 |
| [Bug fix](TEST-04.md) | TEST-04 plus the rule protecting the failed behavior | ARC-62–63, ARC-66 |
| Refactor | CODE-01, CODE-02, CODE-03, CODE-07, ARCH-06 | Check module boundaries |
| Changed behavior, including UI or background jobs | TEST-01, TEST-06, TEST-07 | ARC-61–63, ARC-66 |

For a new or changed list or history surface, follow links from architecture §3 into split `docs/architecture/` detail documents when present and find the published contract. Test one more match than fits. Verify effective source read bounds (including through reused helpers), response bounds (default and maximum cap), cursor continuity across page boundaries (stable order with unique tie-breaker, no leaked lookahead row, clean final-page termination), and caller compatibility.

For an outbound call, inspect the real transport or helper for a deadline, follow the project's retry and failure contract, and test a stalled call. For a fix, reproduce the failure before checking the repair.

## Local rule pages

The NODE prefix preserves older references across three packs. JavaScript covers 04, 06 and 10. TypeScript covers 01, 02, 03 and 07. Node.js covers 05, 08 and 09.

| Rule | When to read |
| --- | --- |
| [DATA-01](DATA-01.md) | Loading related records |
| [DATA-02](DATA-02.md) | Filtering, sorting or counting results |
| [DATA-03](DATA-03.md) | Listing, paging or exporting records |
| [DATA-04](DATA-04.md) | Writing related records |
| [DATA-05](DATA-05.md) | Reading wide records |
| [DATA-06](DATA-06.md) | Updating shared state |
| [DATA-07](DATA-07.md) | Changing a stored field or shared model |
| [ERR-01](ERR-01.md) | Handling a failure |
| [ERR-02](ERR-02.md) | Distinguishing empty and failed reads |
| [ERR-03](ERR-03.md) | Setting deadlines and retry policy |
| [ERR-04](ERR-04.md) | Reporting user-visible failures |
| [ERR-05](ERR-05.md) | Checking prerequisites |
| [ERR-06](ERR-06.md) | Wrapping an error |
| [ERR-07](ERR-07.md) | Recording operational failures |
| [SEC-01](SEC-01.md) | Supplying credentials |
| [SEC-02](SEC-02.md) | Using input in a query or output |
| [SEC-03](SEC-03.md) | Accessing protected resources |
| [SEC-04](SEC-04.md) | Accepting writable fields |
| [SEC-05](SEC-05.md) | Logging sensitive operations |
| [SEC-06](SEC-06.md) | Opening files by user input |
| [SEC-07](SEC-07.md) | Serializing a response |
| [SEC-08](SEC-08.md) | Handling costly or sensitive requests |
| [SEC-09](SEC-09.md) | Advancing a business workflow |
| [ARCH-01](ARCH-01.md) | Replacing a provider |
| [ARCH-02](ARCH-02.md) | Adding an entry point |
| [ARCH-03](ARCH-03.md) | Reading business state |
| [ARCH-04](ARCH-04.md) | Reading configuration |
| [ARCH-05](ARCH-05.md) | Testing external effects |
| [ARCH-06](ARCH-06.md) | Connecting modules |
| [CODE-01](CODE-01.md) | Simplifying control flow |
| [CODE-02](CODE-02.md) | Scoping a change |
| [CODE-03](CODE-03.md) | Choosing what to share |
| [CODE-04](CODE-04.md) | Naming an operation |
| [CODE-05](CODE-05.md) | Reading a sequence of steps |
| [CODE-06](CODE-06.md) | Reusing behavior |
| [CODE-07](CODE-07.md) | Defining a contract |
| [API-01](API-01.md) | Submitting a change |
| [API-02](API-02.md) | Calling a dependency |
| [API-03](API-03.md) | Extending an interface |
| [API-04](API-04.md) | Changing a public surface |
| [API-05](API-05.md) | Reading provider data |
| [API-06](API-06.md) | Publishing a contract change |
| [TEST-01](TEST-01.md) | Testing meaningful logic |
| [TEST-02](TEST-02.md) | Choosing assertions |
| [TEST-03](TEST-03.md) | Isolating a check |
| [TEST-04](TEST-04.md) | Repairing a defect |
| [TEST-05](TEST-05.md) | Updating a failing test |
| [TEST-06](TEST-06.md) | Selecting verification |
| [TEST-07](TEST-07.md) | Connecting scenarios and evidence |
| [NODE-01](NODE-01.md) | Receiving an unknown value |
| [NODE-02](NODE-02.md) | Addressing compiler errors |
| [NODE-03](NODE-03.md) | Parsing external data |
| [NODE-04](NODE-04.md) | Starting asynchronous work |
| [NODE-05](NODE-05.md) | Serving concurrent requests |
| [NODE-06](NODE-06.md) | Cancelling work |
| [NODE-07](NODE-07.md) | Handling a thrown value |
| [NODE-08](NODE-08.md) | Importing built-ins |
| [NODE-09](NODE-09.md) | Invoking a child process |
| [NODE-10](NODE-10.md) | Defaulting optional values |
