using Harbor.Data;
using Microsoft.EntityFrameworkCore;

namespace Harbor.Api.Endpoints;

public static class BerthEndpoints
{
    public static void MapBerths(this IEndpointRouteBuilder routes)
    {
        routes.MapGet(Routes.Berths, ListAsync);
        routes.MapGet(Routes.BerthById, async (int id, HarborContext db, CancellationToken ct) =>
            await db.Berths.FindAsync([id], ct) is { } berth ? Results.Ok(berth) : Results.NotFound());
    }

    static async Task<IResult> ListAsync(HarborContext db, CancellationToken ct) =>
        Results.Ok(await db.Berths.ToListAsync(ct));
}
