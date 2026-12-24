using Harbor.Core;
using Microsoft.AspNetCore.Mvc;

namespace Harbor.Api.Controllers;

[ApiController]
[Route("api/[controller]")]
public class BookingsController(IBookingService bookings) : ControllerBase
{
    [HttpPost]
    public async Task<IActionResult> Create(BookingRequest request, CancellationToken ct)
    {
        var result = await bookings.BookAsync(request, ct);
        return result is null ? Conflict() : Ok(result);
    }

    [HttpDelete("{id:guid}")]
    public async Task<IActionResult> Cancel(Guid id, CancellationToken ct)
    {
        await bookings.CancelAsync(id, ct);
        return NoContent();
    }

    [HttpGet("/status")]
    public IActionResult Status() => Ok();

    [NonAction]
    public void Helper() { }
}
