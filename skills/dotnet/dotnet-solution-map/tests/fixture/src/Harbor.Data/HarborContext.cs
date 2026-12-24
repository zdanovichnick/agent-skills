using Harbor.Core;
using Microsoft.EntityFrameworkCore;

namespace Harbor.Data;

public class Berth { public int Id { get; set; } }

public class HarborContext(DbContextOptions<HarborContext> options) : DbContext(options)
{
    public DbSet<Berth> Berths => Set<Berth>();
    public DbSet<Booking> Bookings => Set<Booking>();
}

public class BookingRepository(HarborContext db) : IBookingRepository
{
    public async Task<bool> IsFreeAsync(int berthId, DateOnly from, DateOnly to, CancellationToken ct) =>
        !await db.Bookings.AnyAsync(b => b.BerthId == berthId && b.From < to && from < b.To, ct);

    public async Task AddAsync(Booking booking, CancellationToken ct)
    {
        db.Bookings.Add(booking);
        await db.SaveChangesAsync(ct);
    }

    public Task RemoveAsync(Guid id, CancellationToken ct) => db.Bookings.Where(b => b.Id == id).ExecuteDeleteAsync(ct);

    public Task ExpireUnpaidAsync(DateTimeOffset now, CancellationToken ct) => db.Bookings.Where(b => !b.Paid && b.CreatedAt < now.AddHours(-1)).ExecuteDeleteAsync(ct);
}
