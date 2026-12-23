using System;
using System.Threading;
using System.Threading.Tasks;

namespace Shop;

public enum OrderStatus { Pending, Shipped, Cancelled }

public sealed class Order
{
    public required Guid Id { get; init; }
    public OrderStatus Status { get; set; }
}

public interface IOrderRepository
{
    Task<Order?> FindAsync(Guid id, CancellationToken cancellationToken);
    Task SaveAsync(Order order, CancellationToken cancellationToken);
}

public sealed class OrderService(IOrderRepository repository)
{
    public async Task<bool> CancelAsync(Guid id, CancellationToken cancellationToken)
    {
        var order = await repository.FindAsync(id, cancellationToken);
        if (order is null || order.Status != OrderStatus.Pending)
            return false;

        order.Status = OrderStatus.Cancelled;
        await repository.SaveAsync(order, cancellationToken);
        return true;
    }
}
