# Recipe: MediatR

Targets:

| Target | Effort | Fit |
|---|---|---|
| **Mediator** (`martinothamar/Mediator`, source-generated, MIT — confirm on its NuGet page) | Medium: similar API, different signatures and lifetimes | Codebases that use pipeline behaviors and notifications heavily |
| **Plain services** (direct interfaces, decorators for cross-cutting concerns) | Higher, but removes the dependency entirely | Codebases where most handlers are called from one place |

Fetch Mediator's README section "Differences from MediatR" live before starting; the list below is from it and can move.

## Differences that break the build or change behavior (to Mediator)

| Area | MediatR | Mediator | Action |
|---|---|---|---|
| Handler return type | `Task<T>` | `ValueTask<T>` | Change signatures; never `.Result` a `ValueTask`. Tests that pass `() => sender.Send(...)` to an async assertion can stop compiling (AwesomeAssertions 9.6.0 has no `ThrowAsync` on `Func<ValueTask<T>>`); wrap as `async () => await sender.Send(...)` |
| Pipeline `next` | `RequestHandlerDelegate<TResponse>()` | `MessageHandlerDelegate<TMessage, TResponse>(message, cancellationToken)` | Pass the message and token through in every behavior |
| Default lifetime | Transient handlers | **Singleton** by default | A handler that injects a scoped service (a `DbContext`) becomes a captive dependency, and data from one scope is visible in another (observed: an order stored in one scope was returned from a different one). Set `options.ServiceLifetime` in `AddMediator` to match (`ServiceLifetime.Transient` reproduced MediatR here), or inject a scope factory — decide per handler and say which |
| Generic requests/notifications | Supported | Not supported | Inventory generic request types first; each needs a concrete type or stays out of the mediator |
| DI container | `ServiceFactory` abstraction | `Microsoft.Extensions.DependencyInjection` only | Third-party containers need checking |
| Notification publishing | Publisher strategy configurable | Default `ForeachAwaitPublisher` (sequential); `TaskWhenAllPublisher` for parallel | Match the strategy the app used; characterize handler order and the one-handler-throws case. Observed with the defaults on both sides (MediatR 13.1.0, Mediator 3.0.2): the first handler's exception propagates unchanged and later handlers do not run. The README does not state this |
| Exception handling | `IRequestExceptionHandler` / `IRequestExceptionAction` | `MessageExceptionHandler<TMessage, TResponse>` registered as a pipeline behavior | Port each handler; keep "handled vs rethrow" identical |
| Pipeline behaviors on notifications | Behaviors apply to requests | Behaviors are associated with request messages only | A behavior relied on for notifications needs another home |

Anything the codebase uses that the live README does not cover (stream requests, pre/post processors) goes under "Could not verify" until checked against the README or the source.

## Steps

1. **Inventory** with `file:line`: handlers, behaviors and their registration order, notification handlers, `Publish` call sites, generic request types, exception handlers, scoped dependencies injected into handlers.
2. **Characterize first** (`equivalence-gate.md`): behavior and handler execution order per request type; notification handler order and failure behavior. Run green against MediatR.
3. **Swap per assembly.** Mediator's source generator goes in the outermost (host) project; `Mediator.Abstractions` goes where messages and handlers are defined. With no host (a library plus tests), put both in the project that defines the handlers and report the deviation. Update `using` directives, signatures and behavior delegates. Behavior registration order moves to `options.PipelineBehaviors`, an ordered array.
4. **Set lifetimes deliberately** and enable DI validation (`ValidateScopes`, `ValidateOnBuild`) in a test host so captive dependencies fail at startup instead of in production. With the singleton default, container build fails with `Cannot consume scoped service '...' from singleton '...'`, naming every captive registration (observed: all 10).
5. **Gate** after each assembly. Remove MediatR and any configured license key location only when nothing references it.

## To plain services

Each handler becomes a service behind its own interface; callers inject it directly. Cross-cutting behaviors become decorators (Scrutor is one MIT-licensed option) or ASP.NET Core middleware/filters when they are HTTP concerns. Notifications become an explicit list of handlers the publisher invokes — keep the order and the failure behavior the characterization tests recorded.
