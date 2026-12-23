using System;

namespace Shop;

public static class DiscountCalculator
{
    public static decimal DiscountPercent(decimal orderTotal, bool isGoldMember)
    {
        if (orderTotal < 0)
            throw new ArgumentOutOfRangeException(nameof(orderTotal));

        var percent = 0m;
        if (orderTotal >= 500m)
            percent = 10m;
        else if (orderTotal > 100m)
            percent = 5m;

        if (isGoldMember)
            percent += 5m;

        return Math.Min(percent, 12m);
    }
}
