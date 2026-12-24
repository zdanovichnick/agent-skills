namespace Harbor.Core;

public class BusPublisher(MassTransit.IBus bus) : IPublishEndpoint
{
    public Task Publish<T>(T message, CancellationToken ct) => bus.Publish(message!, ct);
}
