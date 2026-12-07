# .NET support dates

**Source:** Microsoft's .NET and .NET Core support policy page (dotnet.microsoft.com/platform/support/policy/dotnet-core), read on **2026-10-17**.

These dates change when Microsoft revises the policy and when new releases ship. If today's date is later than 2026-10-17 and the target framework in the project is newer than the ones listed, or the finding depends on a date within a few weeks of one in this table, say that the table is dated and name the policy page as the place to confirm.

## Supported on 2026-10-17

| Version | Release type | End of support |
|---|---|---|
| .NET 10 | LTS | 2028-11-14 |
| .NET 9 | STS | 2026-11-10 |
| .NET 8 | LTS | 2026-11-10 |

## Out of support on 2026-10-17

| Version | End of support |
|---|---|
| .NET 7 | 2024-05-14 |
| .NET 6 | 2024-11-12 |
| .NET 5 | 2022-05-10 |
| .NET Core 3.1 | 2022-12-13 |
| .NET Core 3.0 | 2020-03-03 |
| .NET Core 2.x, 1.x | 2018 to 2021 (all out of support) |

The page states even-numbered releases are LTS and odd-numbered releases are STS. The page's tables did not label the release type of the out-of-support rows, so this file does not either.

## How to map a target framework to a version

| Target framework moniker | Version |
|---|---|
| `net10.0` | .NET 10 |
| `net9.0` | .NET 9 |
| `net8.0` | .NET 8 |
| `net7.0`, `net6.0`, `net5.0` | .NET 7, 6, 5 |
| `netcoreapp3.1`, `netcoreapp3.0`, `netcoreapp2.x` | .NET Core 3.1, 3.0, 2.x |
| `netstandard2.0`, `netstandard2.1` | Not a runtime; skip (see PRJ-1) |
| `net48`, `net472`, `net462` and other `net4x` | .NET Framework; separate lifecycle; not tracked here |

## Severity for PRJ-1

- End-of-support date **earlier than today**: High, "out of support since <date>".
- End-of-support date **within about 6 months after today**: Low, "support ends <date>".
- Otherwise: no finding.

On 2026-10-17 this makes `net6.0` and `net7.0` High, and `net8.0` and `net9.0` Low with the date 2026-11-10.
