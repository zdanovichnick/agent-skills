# Compatibility checks

Load this reference when comparing contracts. Choose checks that apply to the affected operations; this is not an instruction to audit the entire application.

| Surface | Compare and qualify |
|---|---|
| Operation identity | HTTP method, route template, API version, route constraints and endpoint availability. A C# handler rename alone need not affect the route. An operationId rename can affect regenerated SDKs even when existing wire calls still work. |
| Request binding | Parameter location/name, requiredness, missing-value behavior, defaults, accepted content types, formats, limits and validation. A new required input or narrower accepted range can reject an old request. Binding from query instead of body changes what the client must send. |
| Request JSON | Effective property names, naming policy, case matching, required presence, null handling, converters, number handling and enum encoding. Nullable annotations, required presence and permission to pass null are separate dimensions. Trace actual options and framework behavior rather than inferring all three from a type annotation. |
| Responses | Status, headers clients use, media type, property names/types, nullability, omission rules, numeric range, date format and error payloads. Removing or renaming output fields can break readers; changing a success code can break a generated client. |
| Additive changes | Added optional request properties are usually compatible for existing callers; check new defaults or validation. Added response properties may break strict consumers but are not automatically a proven break. Added response enum values can break exhaustive consumers; removing allowed request enum values narrows accepted input. Treat request and response uses of shared schemas separately. |
| Serialization and metadata | Check controller and Minimal API JSON configuration separately where relevant. Explicit JSON property aliases can preserve wire names across C# renames. Follow converters, source-generated metadata, Newtonsoft.Json configuration or custom formatters if used; do not assume System.Text.Json everywhere. |
| Behavior beyond schema | Pagination defaults/order, units, timezone semantics, idempotency, concurrency headers and error semantics may change without a schema diff. Include only behavior supported by the requested scope and evidence. Auth scheme or permission changes can affect callers; record the contract effect and keep a broader security review separate. |

## Comparison mechanics

Compare operations by method and effective path, then follow their parameter, request and response schemas. Track schemas reused across input and output; the direction determines whether a restriction is compatible. Preserve meaningful distinctions such as absent vs null, integer vs string and enum labels vs numeric values. Account for the supplied OpenAPI dialect: do not treat syntax differences between dialects as semantic differences without resolving their meaning. Do not flatten allOf/oneOf/anyOf by dropping constraints or alternatives.

Generated documents can omit endpoints, use different transformer settings, or change generator versions. Inspect generation configuration before blaming application code. Document-only comparisons establish changes in the declared contract, not necessarily changes in an executing server. Static source review can miss runtime configuration; state that limit.

## Focused verification examples

- A JSON input field becomes required: replay an old body omitting the field through the isolated test host; compare the old accepted response with the candidate's result. Check custom deserialization and validation before predicting a specific status.
- A response property is renamed in C#: inspect its JSON alias. With an unchanged explicit alias and no other relevant change, avoid flagging a wire rename. If the emitted name changes, show an old consumer lookup that fails.
- A response enum gains a value: identify an existing strict consumer or report a conditional risk. Do not assert that every client breaks.
- A route moves to v2: check whether v1 remains available. A new route alongside the existing one is not removal of the old route.

## Official starting points

Consult the documentation matching the project's actual versions and cite the relevant page in a report when it resolves an uncertain behavior. These are navigation links, not frozen defaults:

- [ASP.NET Core OpenAPI overview](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/openapi/overview)
- [System.Text.Json required properties](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/required-properties)
- [System.Text.Json nullable annotations](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/nullable-annotations)
- [OpenAPI specification](https://spec.openapis.org/oas/)
