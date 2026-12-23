using System;

namespace Shop;

public static class ShippingFee
{
    public static decimal Calculate(decimal orderTotal, bool express)
    {
        if (orderTotal < 0)
            throw new ArgumentOutOfRangeException(nameof(orderTotal));

        var fee = orderTotal >= 50m ? 0m : 4.99m;
        return express ? fee + 10m : fee;
    }
}
