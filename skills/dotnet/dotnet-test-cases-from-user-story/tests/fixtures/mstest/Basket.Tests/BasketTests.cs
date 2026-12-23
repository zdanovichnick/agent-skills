using Microsoft.VisualStudio.TestTools.UnitTesting;
using Shop;

namespace Shop.Tests;

[TestClass]
public class BasketTests
{
    [TestMethod]
    public void Total_EmptyBasket_IsZero()
    {
        Assert.AreEqual(0m, new Basket().Total);
    }
}
