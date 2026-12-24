using Microsoft.AspNetCore.SignalR;

namespace Harbor.Api;

public class BerthHub : Hub
{
    public Task Watch(int berthId) => Groups.AddToGroupAsync(Context.ConnectionId, $"berth-{berthId}");
}
