# Verify .NET support status

For PRJ-1, check [Microsoft's .NET support policy](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core) and record the date checked. A public lookup needs only the framework version. If you cannot reach the source, put current support status under coverage limits instead of turning this snapshot into a confirmed finding.

## Snapshot checked December 7, 2026

| Target | Release type | End of support |
| --- | --- | --- |
| `net11.0` | STS | 2028-11-14 |
| `net10.0` | LTS | 2028-11-14 |
| `net9.0` | STS | 2026-11-10 |
| `net8.0` | LTS | 2026-11-10 |
| `net7.0` | STS | 2024-05-14 |
| `net6.0` | LTS | 2024-11-12 |

Strip platform suffixes from the target framework when identifying the base runtime, for example `net10.0-windows` maps to .NET 10. `netstandard` is an API contract. `net4x` and platform-specific workloads have separate lifecycle guidance. Use the official table to verify other releases and pre-release support.
