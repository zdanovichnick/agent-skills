# Exit options

Present these per exposed package, with the live terms quoted. The user picks; the skill does not.

| Option | What it takes | What it costs | Watch for |
|---|---|---|---|
| **License it** | Buy, or register for a free tier the user says they qualify for | Money or registration; possibly a license key in configuration | The key is a secret: configuration or a secret store, never source. Eligibility can lapse (revenue growth); note the re-check |
| **Pin to the last open-source version** | An upper-bound range (`[7,8)`) or exact pin, plus a bot ignore rule | Frozen features; security fixes only if the maintainer keeps patching that line | On approval, run `dotnet list <solution> package --vulnerable --include-transitive` against the pinned version and report what it finds. A pin with a known advisory is not a safe exit |
| **Migrate** | A recipe in this folder, behind the equivalence gate | Engineering time proportional to usage count | Default-behavior differences between libraries — each recipe lists the ones that change runtime results |
| **Switch to a community fork** | Replace the package ID; usually a namespace change | Depends on the fork's maintenance | Read the fork's license file and its own statement of affiliation; a fork's continuity is not guaranteed |

## Questions to ask (AskUserQuestion, one per package)

1. Does the organization already hold a license for this package?
2. If not, which option: license, pin, migrate, or decide later? Quote the free-tier terms in the question so the user can judge eligibility themselves.

Record each answer verbatim in the report. "Decide later" means the package is reported with its exposure and no write is made.

## Sizing a migration before proposing it

Count usages so the user can weigh migrate against license:

- FluentAssertions: files containing `.Should()`; projects referencing the package.
- AutoMapper: `CreateMap<` calls, `Profile` subclasses, `IMapper` injections, `ProjectTo<` calls, custom resolvers and converters.
- MediatR: `IRequestHandler<`, `INotificationHandler<`, `IPipelineBehavior<`, `ISender`/`IMediator` injections, `Publish(` calls, generic request types.

Give the counts with the grep pattern used, so the number can be reproduced.
