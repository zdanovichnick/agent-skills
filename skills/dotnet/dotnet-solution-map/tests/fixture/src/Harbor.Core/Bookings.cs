namespace Harbor.Core;

public sealed record BookingRequest(int BerthId, DateOnly From, DateOnly To, decimal Price);
public sealed record Booking(Guid Id, int BerthId, DateOnly From, DateOnly To, bool Paid, DateTimeOffset CreatedAt);
public sealed record BookingCreated(Guid BookingId);

public interface IBookingService
{
    Task<Booking?> BookAsync(BookingRequest request, CancellationToken ct);
    Task CancelAsync(Guid id, CancellationToken ct);
}

public interface IBookingRepository
{
    Task<bool> IsFreeAsync(int berthId, DateOnly from, DateOnly to, CancellationToken ct);
    Task AddAsync(Booking booking, CancellationToken ct);
    Task RemoveAsync(Guid id, CancellationToken ct);
    Task ExpireUnpaidAsync(DateTimeOffset now, CancellationToken ct);
}

public interface IPaymentGateway
{
    Task<bool> ChargeAsync(decimal amount, CancellationToken ct);
}

public interface IPublishEndpoint
{
    Task Publish<T>(T message, CancellationToken ct);
}
