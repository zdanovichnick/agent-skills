using System.Text.RegularExpressions;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

namespace SolutionMap;

public sealed class EntryPoint
{
    public string Id { get; set; } = "";
    public required string Kind { get; init; }
    public required string Title { get; init; }
    public required string At { get; init; }
    public required string Project { get; init; }
    public string? Note { get; init; }
    public string? Handler { get; init; }
    public List<int> Roots { get; } = [];
    internal List<(SyntaxNode Node, string Name)> Bodies = [];
}

public sealed record DataStore(string Name, string At, string Project, List<string> Sets);

/// <summary>Finds where work starts: HTTP routes, pages, hubs, jobs, message handlers, functions and Main.</summary>
public sealed class EntryPoints(Solution solution, Code code)
{
    static readonly HashSet<string> Verbs = ["Get", "Post", "Put", "Delete", "Patch", "Head", "Options"];
    static readonly HashSet<string> BuilderTypes = ["IEndpointRouteBuilder", "WebApplication", "RouteGroupBuilder", "IVersionedEndpointRouteBuilder", "ConnectionEndpointRouteBuilder"];

    readonly HashSet<(string, string, string)> seen = [];
    public List<EntryPoint> Found { get; } = [];
    public List<DataStore> Stores { get; } = [];

    public void Scan()
    {
        foreach (var unit in code.Units.Where(u => !u.Project.IsTest))
        {
            foreach (var tree in unit.Trees)
            {
                var root = tree.GetRoot();
                if (root.ChildNodes().OfType<GlobalStatementSyntax>().FirstOrDefault() is { } first)
                    Add(unit, "start", "Program (top-level statements)", first, null, (root, "Program"));
                foreach (var type in root.DescendantNodes().OfType<TypeDeclarationSyntax>()) Type(unit, type);
                foreach (var call in root.DescendantNodes().OfType<InvocationExpressionSyntax>())
                    if (unit.Project.Kind == "Aspire host") Hosted(unit, call); else Call(unit, call);
            }
            Pages(unit);
        }
        var order = solution.Projects.Select(p => p.Name).ToList();
        var sorted = Found.OrderBy(e => order.IndexOf(e.Project)).ThenBy(e => e.Kind == "start" ? 0 : 1).ToList();
        Found.Clear();
        Found.AddRange(sorted);
        var n = 0;
        foreach (var e in Found) e.Id = $"E{++n}";
    }

    void Add(Unit unit, string kind, string title, SyntaxNode at, string? note, params (SyntaxNode, string)[] bodies) =>
        AddAt(unit, kind, title, code.At(at), note, bodies);

    void AddAt(Unit unit, string kind, string title, string at, string? note, params (SyntaxNode, string)[] bodies)
    {
        if (!seen.Add((unit.Project.Name, at, title))) return;
        var e = new EntryPoint { Kind = kind, Title = title, At = at, Project = unit.Project.Name, Note = note, Handler = kind == "http" && bodies.Length > 0 && bodies[0].Item2 != "handler" ? bodies[0].Item2 : null };
        e.Bodies.AddRange(bodies);
        Found.Add(e);
    }

    void Type(Unit unit, TypeDeclarationSyntax type)
    {
        var model = code.Model(type.SyntaxTree);
        if (model.GetDeclaredSymbol(type) is not { } symbol) return;
        var name = type.Identifier.ValueText;
        var bases = Code.BaseNames(symbol);
        var methods = type.Members.OfType<MethodDeclarationSyntax>().ToList();

        if (bases.Contains("DbContext") || bases.Contains("IdentityDbContext"))
            Stores.Add(new(name, code.At(type), unit.Project.Name, type.Members.OfType<PropertyDeclarationSyntax>().Select(p => p.Type).OfType<GenericNameSyntax>().Where(g => g.Identifier.ValueText is "DbSet" or "IDbSet").Select(g => g.TypeArgumentList.Arguments[0].ToString()).Order().ToList()));

        foreach (var main in methods.Where(m => m.Identifier.ValueText == "Main" && Has(m, SyntaxKind.StaticKeyword) && unit.Project.Kind != "Library"))
            Add(unit, "start", $"{name}.Main", main, null, (main, $"{name}.Main"));
        foreach (var m in methods)
            if ((Attr(m.AttributeLists, "Function") ?? Attr(m.AttributeLists, "FunctionName")) is { } f)
            {
                var trigger = m.ParameterList.Parameters.SelectMany(p => p.AttributeLists.SelectMany(l => l.Attributes)).FirstOrDefault(a => Name(a).EndsWith("Trigger"));
                Add(unit, "function", $"{Text(f, model) ?? m.Identifier.ValueText} ({(trigger is null ? "trigger not found" : Name(trigger)[..^7])})", m, null, (m, $"{name}.{m.Identifier.ValueText}"));
            }
        if (Has(type, SyntaxKind.AbstractKeyword)) return;

        Controller(unit, type, symbol, methods, bases, model);

        if (bases.Contains("BackgroundService") || bases.Contains("IHostedService"))
            Job("job", $"{name} (hosted service)", "ExecuteAsync", "StartAsync");
        else if (bases.Contains("IJob") || bases.Contains("IInvocable"))
            Job("job", $"{name} (scheduled job)", "Execute", "Invoke");
        foreach (var handled in Code.Parents(symbol).Where(Code.IsMessageInterface))
            foreach (var m in methods.Where(m => m.Identifier.ValueText is "Consume" or "Handle" or "HandleAsync" && m.ParameterList.Parameters.Count > 0 && m.ParameterList.Parameters[0].Type!.ToString().Contains(handled.TypeArguments[0].Name)))
                Add(unit, "message", $"{handled.TypeArguments[0].Name} → {name}", m, null, (m, $"{name}.{m.Identifier.ValueText}"));
        if (bases.Contains("Endpoint") || bases.Contains("EndpointWithoutRequest"))
            foreach (var c in methods.Where(m => m.Identifier.ValueText == "Configure").SelectMany(m => m.DescendantNodes().OfType<InvocationExpressionSyntax>()))
                if (c.Expression is IdentifierNameSyntax { Identifier.ValueText: var v } && Verbs.Contains(v) && c.ArgumentList.Arguments.Count > 0)
                    Add(unit, "http", $"{v.ToUpperInvariant()} {Slash(Shown(c.ArgumentList.Arguments[0].Expression, model))}", c, null, methods.Where(m => m.Identifier.ValueText is "HandleAsync" or "ExecuteAsync").Select(m => ((SyntaxNode)m, $"{name}.{m.Identifier.ValueText}")).ToArray());

        void Job(string kind, string title, params string[] names)
        {
            var body = methods.FirstOrDefault(m => names.Contains(m.Identifier.ValueText));
            if (body is null) Add(unit, kind, title, type, "Its run method is inherited or generated.");
            else Add(unit, kind, title, body, null, (body, $"{name}.{body.Identifier.ValueText}"));
        }
    }

    void Controller(Unit unit, TypeDeclarationSyntax type, INamedTypeSymbol symbol, List<MethodDeclarationSyntax> methods, HashSet<string> bases, SemanticModel model)
    {
        var name = type.Identifier.ValueText;
        var isController = !Attrs(type.AttributeLists, "NonController").Any() && (bases.Contains("ControllerBase") || bases.Contains("Controller") || bases.Contains("ApiController") || Attrs(type.AttributeLists, "ApiController").Any() || bases.Any(b => b.EndsWith("Controller")));
        var prefixes = new List<string>();
        string? area = null;
        for (var t = symbol; t is not null; t = t.BaseType)
            foreach (var d in t.DeclaringSyntaxReferences.Select(r => r.GetSyntax()).OfType<TypeDeclarationSyntax>())
            {
                area ??= Attr(d.AttributeLists, "Area") is { } x ? Shown(x, code.Model(d.SyntaxTree)) : null;
                if (prefixes.Count == 0 || t.Equals(symbol, SymbolEqualityComparer.Default)) prefixes.AddRange(Attrs(d.AttributeLists, "Route").Concat(Attrs(d.AttributeLists, "RoutePrefix")).Select(a => Shown(First(a), code.Model(d.SyntaxTree))));
            }

        foreach (var m in methods)
        {
            var action = m.Identifier.ValueText;
            var routes = new List<(string Verb, string? Template)>();
            foreach (var a in m.AttributeLists.SelectMany(l => l.Attributes))
            {
                var an = Name(a);
                if (an.StartsWith("Http") && Verbs.Contains(an[4..])) routes.Add((an[4..].ToUpperInvariant(), First(a) is { } x ? Shown(x, model) : null));
            }
            var own = Attrs(m.AttributeLists, "Route").Select(a => Shown(First(a), model)).ToList();
            if (routes.Count == 0 && !isController) continue;
            if (routes.Count == 0)
            {
                if (!Has(m, SyntaxKind.PublicKeyword) || Has(m, SyntaxKind.StaticKeyword) || Has(m, SyntaxKind.OverrideKeyword) || Attrs(m.AttributeLists, "NonAction").Any()) continue;
                routes.Add(("ANY", null));
            }
            if (own.Count > 0) routes = routes.SelectMany(r => r.Template is null ? own.Select(o => (r.Verb, (string?)o)) : [r]).ToList();

            var shortName = name.EndsWith("Controller") ? name[..^10] : name;
            foreach (var (verb, template) in routes)
            {
                var conventional = template is null && prefixes.Count == 0;
                var paths = conventional ? [Join(area ?? "", $"{shortName}/{action}")]
                    : template is { } abs && (abs.StartsWith('/') || abs.StartsWith("~/")) ? [abs.TrimStart('~')]
                    : (prefixes.Count == 0 ? [""] : prefixes).Select(p => Join(p, template ?? ""));
                foreach (var p in paths)
                    Add(unit, "http", $"{verb} {Slash(p.Replace("[controller]", shortName, StringComparison.OrdinalIgnoreCase).Replace("[action]", action, StringComparison.OrdinalIgnoreCase).Replace("[area]", area, StringComparison.OrdinalIgnoreCase))}", m,
                        conventional ? RouteNotes.Conventional(code, area) : null, (m, $"{name}.{action}"));
            }
        }
    }

    void Call(Unit unit, InvocationExpressionSyntax call)
    {
        if (call.Expression is not MemberAccessExpressionSyntax { Name: var member, Expression: var receiver }) return;
        var method = member.Identifier.ValueText;
        if (!method.StartsWith("Map") || method == "MapGroup") return;
        var args = call.ArgumentList.Arguments;
        var model = code.Model(call.SyntaxTree);

        if (member is GenericNameSyntax { TypeArgumentList.Arguments: [var service] } && method is "MapHub" or "MapGrpcService")
        {
            var type = model.GetTypeInfo(((GenericNameSyntax)member).TypeArgumentList.Arguments[0]).Type;
            var path = method == "MapHub" && args.Count > 0 ? Shown(args[0].Expression, model) : null;
            var actions = type?.DeclaringSyntaxReferences.Select(r => r.GetSyntax()).OfType<TypeDeclarationSyntax>().SelectMany(t => t.Members.OfType<MethodDeclarationSyntax>()).Where(m => Has(m, SyntaxKind.PublicKeyword) && (method == "MapHub" || Has(m, SyntaxKind.OverrideKeyword))).ToList() ?? [];
            if (actions.Count == 0) Add(unit, method == "MapHub" ? "hub" : "grpc", $"{member}{(path is null ? "" : " " + path)}", call, "The service type or its methods are not in this solution.");
            foreach (var m in actions) Add(unit, method == "MapHub" ? "hub" : "grpc", $"{type!.Name}.{m.Identifier.ValueText}{(path is null ? "" : " on " + Slash(path))}", m, null, (m, $"{type.Name}.{m.Identifier.ValueText}"));
            return;
        }

        var verb = method[3..];
        var known = Verbs.Contains(verb) || verb is "Methods" or "HealthChecks" || (verb == "" && args.Count == 2);
        if (!known || args.Count == 0) return;
        var texts = args.Select(a => Text(a.Expression, model)).ToList();
        var pathAt = texts.FindIndex(t => t is not null);
        var handler = args.Select(a => a.Expression).LastOrDefault(e => e is LambdaExpressionSyntax || code.Resolve(model, e) is IMethodSymbol);
        var builder = model.GetTypeInfo(receiver).Type?.Name ?? "";
        if (handler is null && verb != "HealthChecks" && !BuilderTypes.Contains(builder)) return;
        if (args.Any(a => code.Resolve(model, a.Expression) is IParameterSymbol { Type: INamedTypeSymbol { TypeKind: TypeKind.Delegate } or { Name: "RequestDelegate" or "Delegate" } })) return;
        if (verb == "" && !(BuilderTypes.Contains(builder) && pathAt == 0)) return;

        var body = handler is LambdaExpressionSyntax ? (handler, "handler") : handler is not null && code.Resolve(model, handler) is IMethodSymbol target && Code.Declaration(target) is { } d ? (d, Code.Short(target)) : ((SyntaxNode, string)?)null;
        var verbs = verb switch
        {
            "" => "ANY",
            "HealthChecks" => "GET",
            "Methods" when args.Count > 1 => string.Join(",", args[1].DescendantNodes().OfType<LiteralExpressionSyntax>().Select(l => l.Token.ValueText.ToUpperInvariant()).DefaultIfEmpty("ANY")),
            _ => verb.ToUpperInvariant(),
        };
        var template = pathAt >= 0 ? texts[pathAt]! : args[0].Expression is LambdaExpressionSyntax || handler == args[0].Expression ? "" : "{" + args[0].Expression + "}";
        foreach (var (prefix, proven) in Prefix(receiver, model, 0).Distinct())
        {
            var title = $"{verbs} {(proven || verb == "HealthChecks" ? "" : "…")}{Slash(Join(prefix, template))}";
            var note = verb == "HealthChecks" ? "Health check." : proven ? null : RouteNotes.PrefixUnknown;
            if (body is { } b) Add(unit, "http", title, call, note, b); else Add(unit, "http", title, call, note);
        }
    }

    void Hosted(Unit unit, InvocationExpressionSyntax call)
    {
        if (call.Expression is not MemberAccessExpressionSyntax { Name: var member } || !member.Identifier.ValueText.StartsWith("Add")) return;
        var typed = member is GenericNameSyntax g ? g.TypeArgumentList.Arguments[0].ToString().Split('.')[^1] : null;
        var texts = call.ArgumentList.Arguments.Select(a => Text(a.Expression, code.Model(call.SyntaxTree))).OfType<string>().Select(t => Path.GetFullPath(Path.Combine(unit.Project.Dir, t.Replace('\\', '/')))).ToList();
        var target = solution.Projects.FirstOrDefault(p => p != unit.Project && (typed == Regex.Replace(p.Name, @"\W", "_") || texts.Contains(p.Dir) || texts.Contains(p.FullPath)));
        if (target is not null && !unit.Project.Runs.Any(r => r.To == target.Path)) unit.Project.Runs.Add(new(target.Path, code.At(call), false));
    }

    IEnumerable<(string Prefix, bool Proven)> Prefix(ExpressionSyntax e, SemanticModel model, int depth)
    {
        if (depth > 8) return [("", false)];
        if (model.GetTypeInfo(e).Type?.Name is "WebApplication") return [("", true)];
        switch (e)
        {
            case ParenthesizedExpressionSyntax p: return Prefix(p.Expression, model, depth);
            case InvocationExpressionSyntax { Expression: MemberAccessExpressionSyntax m } call:
                var inner = Prefix(m.Expression, model, depth + 1);
                if (m.Name.Identifier.ValueText != "MapGroup") return inner;
                var text = call.ArgumentList.Arguments.Count == 0 ? "" : Text(call.ArgumentList.Arguments[0].Expression, model);
                return inner.Select(i => (Join(i.Prefix, text ?? "{" + call.ArgumentList.Arguments[0] + "}"), i.Proven && text is not null));
        }
        var symbol = code.Resolve(model, e);
        if (symbol is ILocalSymbol && symbol.DeclaringSyntaxReferences.FirstOrDefault()?.GetSyntax() is VariableDeclaratorSyntax { Initializer.Value: var init })
            return Prefix(init, model, depth + 1);
        if (symbol is IParameterSymbol { ContainingSymbol: IMethodSymbol owner } parameter)
        {
            if (owner.MethodKind == MethodKind.LambdaMethod)
                return [("", parameter.DeclaringSyntaxReferences.FirstOrDefault()?.GetSyntax().Ancestors().OfType<InvocationExpressionSyntax>().FirstOrDefault()?.Expression.ToString().EndsWith("UseEndpoints") == true)];
            var sites = code.CallsNamed(owner.Name).Where(c => code.Resolve(code.Model(c.SyntaxTree), c) is not IMethodSymbol s || Code.Key(s) == Code.Key(owner)).ToList();
            var found = sites.SelectMany(site =>
            {
                var m = code.Model(site.SyntaxTree);
                var reduced = owner.IsExtensionMethod && code.Resolve(m, site) is null or IMethodSymbol { ReducedFrom: not null };
                var index = parameter.Ordinal - (reduced ? 1 : 0);
                var arg = index < 0 ? (site.Expression as MemberAccessExpressionSyntax)?.Expression : site.ArgumentList.Arguments.ElementAtOrDefault(index)?.Expression;
                return arg is null ? [("", false)] : Prefix(arg, m, depth + 1);
            }).ToList();
            return found.Count == 0 ? [("", false)] : found;
        }
        return [("", false)];
    }

    void Pages(Unit unit)
    {
        foreach (var file in unit.Project.Pages)
        {
            var line = 0;
            foreach (var text in File.ReadLines(file))
            {
                line++;
                var page = Regex.Match(text, "^\\s*@page(?:\\s+\"([^\"]*)\")?\\s*$");
                if (!page.Success) continue;
                var type = Path.GetFileNameWithoutExtension(file);
                var behind = unit.Trees.FirstOrDefault(t => t.FilePath.Equals(file + ".cs", StringComparison.OrdinalIgnoreCase))?.GetRoot().DescendantNodes().OfType<MethodDeclarationSyntax>()
                    .Where(m => Regex.IsMatch(m.Identifier.ValueText, "^On(Get|Post|Put|Delete|Initialized|ParametersSet)")).Select(m => ((SyntaxNode)m, $"{type}.{m.Identifier.ValueText}")).ToArray() ?? [];
                var razor = file.EndsWith(".razor", StringComparison.OrdinalIgnoreCase);
                var route = page.Groups[1].Value;
                if (!razor)
                {
                    var rel = Path.GetRelativePath(unit.Project.Dir, file).Replace('\\', '/')[..^7];
                    rel = Regex.Replace(rel, "^Pages/", "");
                    rel = Regex.Replace(rel, "^Areas/([^/]+)/Pages/", "$1/");
                    route = route.StartsWith('/') ? route : Join(Regex.Replace(rel, "(^|/)Index$", ""), route);
                }
                AddAt(unit, "page", $"Page {Slash(route)}", $"{solution.Rel(file)}:{line}", behind.Length == 0 ? "Code inside the page file is not traced." : null, behind);
            }
        }
    }

    static string Slash(string p) => "/" + p.Trim('/');
    static string Join(string a, string b) => a.Trim('/') is { Length: > 0 } x ? b.Trim('/') is { Length: > 0 } y ? $"{x}/{y}" : x : b.Trim('/');
    static bool Has(MemberDeclarationSyntax m, SyntaxKind kind) => m.Modifiers.Any(kind);
    static string Name(AttributeSyntax a) => a.Name.ToString().Split('.')[^1] is var n && n.EndsWith("Attribute") ? n[..^9] : n;
    static IEnumerable<AttributeSyntax> Attrs(SyntaxList<AttributeListSyntax> lists, string name) => lists.SelectMany(l => l.Attributes).Where(a => Name(a) == name);
    static ExpressionSyntax? Attr(SyntaxList<AttributeListSyntax> lists, string name) => Attrs(lists, name).Select(First).FirstOrDefault();
    static ExpressionSyntax? First(AttributeSyntax a) => a.ArgumentList?.Arguments.FirstOrDefault(x => x.NameEquals is null)?.Expression;
    static string Shown(ExpressionSyntax? e, SemanticModel model) => e is null ? "" : Text(e, model) ?? "{" + e + "}";
    static string? Text(ExpressionSyntax e, SemanticModel model) => model.GetConstantValue(e) is { HasValue: true, Value: string s } ? s : null;
}
