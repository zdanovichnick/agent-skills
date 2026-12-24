using Harbor.Core;
using MassTransit;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;

var builder = Host.CreateApplicationBuilder(args);
builder.Services.AddSingleton<ReceiptWriter>();
builder.Services.AddMassTransit(x => x.AddConsumer<BookingCreatedConsumer>());
builder.Build().Run();

public class BookingCreatedConsumer(ReceiptWriter receipts) : IConsumer<BookingCreated>
{
    public Task Consume(ConsumeContext<BookingCreated> context) => receipts.WriteAsync(context.Message.BookingId, context.CancellationToken);
}

public class ReceiptWriter
{
    public Task WriteAsync(Guid bookingId, CancellationToken ct) => File.WriteAllTextAsync($"receipts/{bookingId}.txt", "Paid", ct);
}
