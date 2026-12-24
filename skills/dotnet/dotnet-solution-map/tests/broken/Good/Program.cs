var app = WebApplication.CreateBuilder(args).Build();
app.MapGet("/</script><script>document.title='owned'</script>", () => "x");
app.MapGet("/<img src=x onerror=alert(1)>", () => "y");
app.Run();
