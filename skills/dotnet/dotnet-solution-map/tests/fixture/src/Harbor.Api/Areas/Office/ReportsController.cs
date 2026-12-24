using Microsoft.AspNetCore.Mvc;

namespace Harbor.Api.Areas.Office;

[Area("Office")]
public abstract class OfficeController : Controller;

public class ReportsController : OfficeController
{
    [HttpGet]
    public IActionResult Monthly() => View();
}
