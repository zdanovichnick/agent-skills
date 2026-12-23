using System;
using System.Collections.Generic;
using System.Linq;

namespace Shop;

public sealed class Basket
{
    private readonly List<(decimal Price, int Quantity)> _lines = [];

    public void Add(decimal price, int quantity)
    {
        if (quantity < 1)
            throw new ArgumentOutOfRangeException(nameof(quantity));
        _lines.Add((price, quantity));
    }

    public decimal Total => _lines.Sum(l => l.Price * l.Quantity);
}
