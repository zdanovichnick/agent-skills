using Harbor.Api;
using Harbor.Api.Endpoints;
using Harbor.Core;
using Harbor.Data;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
builder.Services.AddSignalR();
builder.Services.AddDbContext<HarborContext>(o => o.UseNpgsql(builder.Configuration.GetConnectionString("Harbor")));
builder.Services.AddScoped<IBookingService, BookingService>();
builder.Services.AddScoped<IBookingRepository, BookingRepository>();
builder.Services.AddHttpClient<IPaymentGateway, CardGateway>();
builder.Services.AddScoped<IPublishEndpoint, BusPublisher>();
builder.Services.AddHostedService<ExpiryJob>();

var app = builder.Build();
app.MapDefaultControllerRoute();
app.MapHub<BerthHub>("/live/berths");
app.MapGroup("/api").MapGroup("v2").MapBerths();
app.MapGet("/ping", () => "ok");
app.Run();
