---
name: dotnet-ef-query-detective
description: Investigate slow Entity Framework Core queries and propose evidence-backed fixes. Use for EF Core N+1 queries, slow LINQ, excessive database round trips, large result sets or query plan analysis. Does not perform general database security audits or schema migrations.
license: MIT
metadata:
  version: "0.1.0"
---

# .NET EF Core Query Detective

Find the likely cause of a reported EF Core query performance problem and show how to verify an improvement without changing semantics. A source-only inspection identifies hypotheses, not measured bottlenecks. Follow the user's requested scope; default to a read-only report unless a fix is requested.

## Establish evidence

Identify the slow endpoint or job, EF Core and provider versions, database engine, relevant query and observed symptom. Review existing SQL logs, query counts, traces, execution plans, tests and benchmarks if supplied. Never invent measurements, data volumes, indexes or a query plan. When evidence is absent, identify the smallest useful measurement and label conclusions unverified.

Trace the actual request path through query construction, enumeration, navigation loading, mapping and serialization. Look for repeated round trips, lazy loading inside loops, premature materialization, over-fetching, tracking on read-only paths, multiple collection joins, non-sargable predicates, missing pagination and repeated queries. A suspicious pattern alone is not proof of an N+1 or slow query. Check whether a projection, eager loading, split queries or no-tracking would preserve the needed behavior; each has tradeoffs.

## Compare practical remedies

For each actionable finding cite file and line, explain the concrete request and observable or suspected cost, provide the narrowest change and state assumptions. Compare old and proposed result semantics: filters, ordering and stable pagination, nulls, duplicate rows, transaction consistency, entity tracking and later updates. Explain potential extra round trips or consistency issues with split queries and provider/version-specific translation. Consider indexes only after inspecting existing indexes and, where available, actual plans; discuss write/storage costs. Never apply schema changes merely as part of a review.

## Verify when feasible

Use a representative, isolated environment and synthetic or authorized data. Record provider and versions, data distribution, parameters, query counts, duration distribution, returned rows and comparable conditions. Capture generated SQL and actual execution plans using the project's approved tools when available; account for warmup, caching and variance. Avoid logging sensitive parameter values. Never connect to or load-test production just because credentials exist. Run scoped existing tests and targeted checks when requested and feasible. A semantic regression test must compare relevant results, not just query text. State exact commands and actual results, with unavailable checks clearly marked.

Report findings by impact and confidence: observed, source-inferred, or unknown. Include evidence, proposed change, verification, tradeoffs and coverage limits. If no cause is established, say what was checked and what evidence would distinguish remaining hypotheses. Never claim a speedup without measured comparable runs. Consult current official EF Core documentation for provider/version-specific behavior.
