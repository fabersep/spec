# Engineering principles behind the coding standards

Use a rule ID to find the idea behind a decision, see how another system applies it, and check where FaberSEP makes a choice of its own. This guide covers the **59 rules under review**. The installed catalog determines which rules are active. See the current [core](../../standards/universal.md) and [stack](../../standards/stacks/node-typescript.md) for comparison. The [worked examples](README.md) illustrate selected decisions.

[Data](#data) · [Errors](#errors) · [Security](#security) · [Architecture](#architecture) · [Code](#code) · [APIs](#apis) · [Tests](#tests) · [JavaScript](#javascript) · [TypeScript](#typescript) · [Node.js](#nodejs)

## How to read the sources

The middle column credits a published principle, specification or implementation. The last column gives our interpretation. A framework example demonstrates one way to achieve an outcome. Frameworks, thresholds and naming conventions remain project choices unless a project contract requires them.

For example, [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html) describes a migration strategy. We apply it to shared fields when old and new clients can coexist. A local variable rename has no such compatibility window.

## Data

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| DATA-01 · Avoid repeated reads | Microsoft, [Efficient Querying](https://learn.microsoft.com/en-us/ef/core/performance/efficient-querying), N+1 queries | Batch related reads when possible. If the provider only accepts individual calls, limit concurrency and measure round trips. |
| [DATA-02](DATA-02.md) · Compute near the data | Django, [Database access optimization](https://docs.djangoproject.com/en/5.2/topics/db/optimization/) | Push filters and aggregates to the store for growing collections. Skip totals when the caller needs only the next page. |
| [DATA-03](DATA-03.md) · Bound list reads | Spring Data, [Slice and Page](https://docs.spring.io/spring-data/commons/reference/repositories/query-methods-details.html) · OWASP, [API4](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) | Cap ordinary reads and responses. For next-page navigation, prefer one extra row when the source permits it. Keep the extra row out of the response. |
| DATA-04 · Keep dependent writes consistent | PostgreSQL, [Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html) · Microsoft, [Compensating Transaction](https://learn.microsoft.com/en-us/azure/architecture/patterns/compensating-transaction) | Use atomic writes for a shared transaction. Across independent systems, specify how to recover from partial completion. Compensation has different guarantees. |
| DATA-05 · Select needed fields | Microsoft, [Efficient Querying](https://learn.microsoft.com/en-us/ef/core/performance/efficient-querying), projection | Fetch the fields the operation needs. A summary view rarely needs the full record and its attachments. |
| DATA-06 · Protect concurrent changes | Microsoft, [Handling Concurrency Conflicts](https://learn.microsoft.com/en-us/ef/core/saving/concurrency) · OWASP, [Business Logic Security](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html) | Test competing writes. Use a conditional update, a lock or a version check suited to the store and the business constraint. |
| [DATA-07](DATA-07.md) · Evolve shared fields | Danilo Sato, [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html), also called Expand and Contract | Introduce the replacement, migrate consumers and data, then retire the old representation once supported clients and rollback paths no longer need it. |

## Errors

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| ERR-01 · Handle failures deliberately | MITRE, [CWE-390](https://cwe.mitre.org/data/definitions/390.html) | Recover, propagate or report the failure. Explain why ignoring a specific expected condition is safe. |
| [ERR-02](ERR-02.md) · Preserve the meaning of a failed read | Jacob Gabrielson, [Avoiding fallback in distributed systems](https://aws.amazon.com/builders-library/avoiding-fallback-in-distributed-systems/) | Keep an unavailable result distinct from a successful empty result. Identify stale data when the product permits it. |
| [ERR-03](ERR-03.md) · Set deadlines and decide whether to retry | AWS, [Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | Retry only transient failures that are safe to repeat within the remaining time. Zero retries can be the right choice. |
| [ERR-04](ERR-04.md) · Explain user-visible failures | W3C WAI, [User Notification](https://www.w3.org/WAI/tutorials/forms/notifications/) · OWASP, [Error Handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) | Describe the impact and a safe next step. Preserve input when safe. Keep internal diagnostics private and state uncertainty when the outcome is unknown. |
| ERR-05 · Reject invalid input early | OWASP, [Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) · Martin Fowler, [Guard Clauses](https://refactoring.com/catalog/replaceNestedConditionalWithGuardClauses.html) | Check prerequisites at the first reliable boundary, before an invalid request can cause a side effect. |
| ERR-06 · Preserve the cause | MDN, [Error.cause](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Error/cause) | Add useful operation context while retaining the original cause for diagnosis. Use the language's own error chaining mechanism. |
| [ERR-07](ERR-07.md) · Record failures once | OpenTelemetry, [Recording errors](https://opentelemetry.io/docs/specs/semconv/general/recording-errors/) · OWASP, [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) | Give one layer responsibility for the terminal failure record. Keep attempt metrics and required audit events separate. The project chooses alerting policy. |

## Security

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| SEC-01 · Protect credentials | OWASP, [Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) | Keep live credentials out of code and templates. Use the project's secret delivery mechanism. |
| SEC-02 · Separate data from instructions | OWASP, [SQL parameters](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html), [command arguments](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html) and [output encoding](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) | Choose the protection for the destination. Bind query values, constrain command arguments and encode rendered content for its context. |
| SEC-03 · Authorize each operation | OWASP, [Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) | Check the caller's permission for the requested action, resource and tenant at the trusted boundary. |
| SEC-04 · Constrain writable inputs | OWASP, [Mass Assignment](https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html) and [Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) | Accept only permitted fields and valid values. A client cannot grant itself a role through a profile update. |
| SEC-05 · Minimize sensitive logs | OWASP, [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), data to exclude | Remove credentials and sensitive personal data from logs, telemetry and error reports. Check automatic capture too. |
| SEC-06 · Contain file access | OWASP, [Path Traversal Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Path_Traversal_Prevention_Cheat_Sheet.html) | Keep the effective destination within an authorized root, including when links redirect a path. Prefer platform mechanisms that enforce containment during access. |
| SEC-07 · Limit response fields | OWASP, [API3: Property-level authorization](https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/) | Expose only fields the caller may receive. A field needed for an internal calculation may still be private. |
| SEC-08 · Limit abuse and resource consumption | OWASP, [API4: Resource consumption](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) and [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) | Apply operation-specific limits. Consider account-level login failures, concurrent work and paid integrations. Select thresholds from product risks. |
| SEC-09 · Enforce business transitions | OWASP, [Business Logic Security](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html) | Recalculate trusted values and check the current state before a transition. Verify that repeating or skipping a step cannot bypass a business rule. |

## Architecture

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| [ARCH-01](ARCH-01.md) · Isolate providers | Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/) | Keep provider types and calls outside business decisions. A small module can be enough. Check that equivalent providers preserve the same behavior. |
| ARCH-02 · Keep handlers focused | Martin Fowler, [Service Layer](https://martinfowler.com/eaaCatalog/serviceLayer.html) | Let the entry point translate inputs and results. Keep business decisions reusable without requiring a new layer for every endpoint. |
| ARCH-03 · Make mutations explicit | Bertrand Meyer's principle, explained by Martin Fowler in [Command Query Separation](https://martinfowler.com/bliki/CommandQuerySeparation.html) | Reads should have no surprising business effects. Returning the created record from a command is acceptable. Separate classes are optional. |
| ARCH-04 · Centralize configuration | Microsoft, [Options pattern](https://learn.microsoft.com/en-us/dotnet/core/extensions/options), validation at startup | Give configuration an owner. Validate required settings and keep defaults consistent. The project chooses the mechanism. |
| ARCH-05 · Keep test bypasses out of business logic | Martin Fowler, [Dependency Injection](https://martinfowler.com/articles/injection.html) · Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/) | Substitute the external collaborator in tests. For a real preview mode, make the suppression of side effects an explicit product behavior. |
| ARCH-06 · Respect dependency direction | Robert C. Martin, [The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html), dependency rule | Keep dependencies pointed toward stable contracts. Follow local module boundaries and avoid cycles without prescribing a folder layout. |

## Code

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| [CODE-01](CODE-01.md) · Keep the main path clear | Martin Fowler, [Replace Nested Conditional with Guard Clauses](https://refactoring.com/catalog/replaceNestedConditionalWithGuardClauses.html) · Robert C. Martin, [Single Responsibility](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html) | Resolve short terminal cases early when that makes the main path easier to follow. Preserve cleanup and evaluation order. |
| CODE-02 · Limit change scope | Martin Fowler, [Yagni](https://martinfowler.com/bliki/Yagni.html) · Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html) | Implement today's requested behavior. Keep unrelated cleanup out of the change and remove debris introduced by the work. |
| CODE-03 · Avoid premature abstraction | Don Roberts’ Rule of Three in Martin Fowler’s [Refactoring](https://martinfowler.com/books/refactoring.html) · Sandi Metz, [The Wrong Abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction) | Treat a third similar case as a prompt to reconsider duplication. Share code when the cases should change together. A single business rule may need one owner immediately. |
| CODE-04 · Name behavior honestly | Robert C. Martin, [Clean Code](https://www.pearson.com/en-us/subject-catalog/p/Martin-Clean-Code-A-Handbook-of-Agile-Software-Craftsmanship/P200000009044/9780136083252), chapter 2, “Meaningful Names” · Google, [Code review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html) | Choose names that communicate intent and reveal important effects. A lookup that sends an invitation needs a clearer contract. |
| CODE-05 · Keep a consistent level of detail | Robert C. Martin, [Clean Code](https://www.pearson.com/en-us/subject-catalog/p/Martin-Clean-Code-A-Handbook-of-Agile-Software-Craftsmanship/P200000009044/9780136083252), chapter 3, “One Level of Abstraction per Function” | Extract low-level work when it obscures the sequence of business steps. Keep a short expression inline when it reads clearly. |
| CODE-06 · Prefer composition | Martin Fowler, [Replace Superclass with Delegate](https://refactoring.com/catalog/replaceSuperclassWithDelegate.html) | Consider delegation when inheritance couples unrelated behavior. Keep a simple hierarchy when it expresses a genuine relationship. |
| CODE-07 · Keep contracts small and reliable | Barbara Liskov and Jeannette Wing, [A Behavioral Notion of Subtyping](https://www.cs.cmu.edu/~wing/publications/LiskovWing94.pdf) · Robert C. Martin, [Interface Segregation](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html) | Consumers should depend only on operations they need. An implementation should honor every behavior it advertises. |

## APIs

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| API-01 · Prevent duplicate effects | Stripe, [Idempotent requests](https://docs.stripe.com/api/idempotent_requests) · OWASP, [Business Logic Security](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html) | Distinguish a repeated submission from a new intent. Protect the operation on the server even when the UI disables repeated taps. |
| API-02 · Bound outbound work | Microsoft, [Bulkhead](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead) · AWS, [Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | Limit in-flight calls and retry budgets per dependency. Coordinate retry ownership to avoid multiplying attempts across layers. |
| API-03 · Keep API conventions consistent | Google, [AIP-193: Errors](https://google.aip.dev/193) · IETF, [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html) | Use the project's error format. We extend the consistency principle to successful responses, dates, pagination and missing values. |
| API-04 · Preserve published behavior | Google, [AIP-180: Backwards compatibility](https://google.aip.dev/180) | Check existing consumers for changes to shape and meaning. Extend the same care to CLI flags, events and file formats. |
| API-05 · Translate provider data | Microsoft, [Anti-Corruption Layer](https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer) | Validate external data and map it to application concepts at the integration boundary. A small conversion function can be sufficient. |
| API-06 · Keep contracts current | OpenAPI Initiative, [OpenAPI Specification 3.1.1](https://spec.openapis.org/oas/v3.1.1.html) | Update the project's authoritative contract, examples and affected generated clients with the change. OpenAPI is one option for HTTP APIs. |

## Tests

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| TEST-01 · Exercise meaningful boundaries | ISTQB, [Foundation Level syllabus](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf), §4.2.2 | Test important decisions, empty inputs, limits and failures. For a page of size 20, consider 19, 20 and 21 matches. |
| TEST-02 · Check observable behavior | Google, [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch12.html), chapter 12 | Check what users or callers can observe. Use test doubles where they isolate dependencies without simulating the behavior being tested. |
| TEST-03 · Keep tests repeatable | Martin Fowler, [Eradicating Non-Determinism in Tests](https://martinfowler.com/articles/nonDeterminism.html) | Control clocks, randomness and shared state. Separate live integration checks from isolated tests and clean up temporary resources. |
| TEST-04 · Protect a fix | Django, [Testing a bug fix](https://docs.djangoproject.com/en/5.2/intro/tutorial05/) | Prefer a check that fails on the defect and passes after repair. Record reproducible steps and results when automation is impractical. |
| TEST-05 · Preserve assertion strength | Google, [What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html) · GitLab, [Test Quarantine Process](https://handbook.gitlab.com/handbook/engineering/testing/quarantine-process/) | Investigate the failure. A changed requirement or a tracked quarantine needs an explicit reason. Removing the check to obtain a passing result hides risk. |
| TEST-06 · Choose checks by risk | Ham Vocke, [The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html) · ISTQB, [Foundation Level syllabus](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf), §5.2 | Use the least costly test that exercises the risk. Add integration, UI or end-to-end coverage where the outcome depends on those boundaries. |
| [TEST-07](TEST-07.md) · Trace acceptance scenarios | NASA, [SWE-052: Bidirectional Traceability](https://swehb.nasa.gov/spaces/SWEHBVC/pages/50888903/SWE-052%2B-%2BBidirectional%2BTraceability) · Cucumber, [Gherkin Reference](https://cucumber.io/docs/gherkin/reference/) | Link affected scenarios to evidence and identify direct scenario tests by feature and scenario. The exact test label is a project convention. A label alone cannot prove the outcome. |

## JavaScript

The ten original stack IDs retain their `NODE` prefix so project exceptions still resolve. The [pack proposal](packs/README.md) groups the rules by the code they apply to.

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| NODE-04 · Handle promise completion | typescript-eslint, [no-floating-promises](https://typescript-eslint.io/rules/no-floating-promises/) | Await, return or deliberately supervise asynchronous work. Discarding a return value alone leaves rejection handling unresolved. |
| NODE-06 · Propagate cancellation and clean up | MDN, [AbortSignal](https://developer.mozilla.org/en-US/docs/Web/API/AbortSignal) · Node.js, [AbortSignal lifecycle](https://nodejs.org/api/globals.html) | Pass cancellation to supporting operations. Release timers, streams and subscriptions owned by the operation on completion, failure or cancellation. |
| [NODE-10](NODE-10.md) · Preserve meaningful falsy values | MDN, [Nullish coalescing](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Nullish_coalescing) | Use a nullish default when only null and undefined mean missing. Preserve a valid zero, empty string or false value. |

## TypeScript

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| NODE-01 · Narrow unknown data | TypeScript, [The unknown type](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-3-0.html) and [Narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html) | Start untrusted values as unknown and establish their type before using them. Keep unavoidable unsafe assumptions local and explain them. |
| NODE-02 · Protect compiler checks | TypeScript, [strict](https://www.typescriptlang.org/tsconfig/strict.html) | Prefer strict checks in new projects. Preserve existing safeguards and plan legacy migrations separately. |
| NODE-03 · Validate at runtime | TypeScript, [Type assertions](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html) · OWASP, [Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) | Validate incoming data before relying on a declared type. A type assertion disappears when TypeScript compiles the program. |
| NODE-07 · Check caught values | TypeScript, [useUnknownInCatchVariables](https://www.typescriptlang.org/tsconfig/useUnknownInCatchVariables.html) | Confirm the shape of the thrown value before reading its properties. Preserve useful diagnostics for unexpected values. |

## Node.js

| Rule and decision | Source | How we apply it |
| --- | --- | --- |
| NODE-05 · Protect the event loop | Node.js, [Event loop and worker pool guidance](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop) | Keep blocking work off busy request paths. Consider the cost and frequency of the operation before adding streaming or workers. |
| NODE-08 · Identify built-in modules | Node.js, [Built-in modules](https://nodejs.org/api/modules.html) | Prefer the explicit `node:` prefix where supported. Some modules require it. Where either spelling works, follow the project's convention. |
| NODE-09 · Separate commands and arguments | Node.js, [Child processes](https://nodejs.org/api/child_process.html) · OWASP, [Command Injection Defense](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html) | Prefer a direct API. When a process is necessary, use a trusted executable and validated arguments without an intervening shell wherever possible. |

## Maintaining this guide

When adding or changing a rule, check the cited section against the decision. Give credit for the specific idea the source supports. Describe any stronger local requirement in the last column. If a rule is based solely on project experience, label it as a project decision and explain the trade-off. Keep the ID stable when a rule moves between packs.
