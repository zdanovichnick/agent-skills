using System.Net.Http.Json;

namespace Harbor.Core;

public class CardGateway(HttpClient http) : IPaymentGateway
{
    public async Task<bool> ChargeAsync(decimal amount, CancellationToken ct)
    {
        var response = await http.PostAsJsonAsync("charges", new { amount }, ct);
        return response.IsSuccessStatusCode;
    }
}

public class InvoiceGateway : IPaymentGateway
{
    public Task<bool> ChargeAsync(decimal amount, CancellationToken ct) => Task.FromResult(false);
}
