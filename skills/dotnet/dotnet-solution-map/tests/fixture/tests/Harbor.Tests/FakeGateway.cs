using Harbor.Core;
namespace Harbor.Tests;
public class FakeGateway : IPaymentGateway { public Task<bool> ChargeAsync(decimal amount, CancellationToken ct) => Task.FromResult(true); }
