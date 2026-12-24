using System.Collections.Concurrent;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

namespace SolutionMap;

public sealed record Unit(Project Project, List<SyntaxTree> Trees);

/// <summary>Parses every project and answers symbol questions. Nothing is compiled to disk or executed.</summary>
public sealed class Code
{
    static readonly string[] Implicit = ["System", "System.IO", "System.Linq", "System.Net.Http", "System.Threading", "System.Threading.Tasks", "System.Collections.Generic"];
    static readonly string[] ImplicitWeb = ["System.Net.Http.Json", "Microsoft.AspNetCore.Builder", "Microsoft.AspNetCore.Hosting", "Microsoft.AspNetCore.Http", "Microsoft.AspNetCore.Routing", "Microsoft.Extensions.Configuration", "Microsoft.Extensions.DependencyInjection", "Microsoft.Extensions.Hosting", "Microsoft.Extensions.Logging"];

    readonly Solution solution;
    readonly Dictionary<SyntaxTree, CSharpCompilation> owners = [];
    readonly ConcurrentDictionary<SyntaxTree, SemanticModel> models = [];
    readonly ILookup<string, InvocationExpressionSyntax> calls;
    public List<Unit> Units { get; } = [];
    public List<INamedTypeSymbol> Types { get; } = [];

    public Code(Solution solution)
    {
        this.solution = solution;
        var options = CSharpParseOptions.Default.WithLanguageVersion(LanguageVersion.Preview);
        foreach (var p in solution.Projects.Where(p => p.IsCSharp))
        {
            var trees = p.Sources.AsParallel().AsOrdered().Select(f => { try { return CSharpSyntaxTree.ParseText(File.ReadAllText(f), options, f); } catch (IOException) { return null; } }).OfType<SyntaxTree>().ToList();
            var broken = trees.Where(t => t.GetDiagnostics().Any(d => d.Severity == DiagnosticSeverity.Error)).ToList();
            foreach (var t in broken.Take(5)) solution.Gaps.Add($"{solution.Rel(t.FilePath)} has syntax errors. What could be parsed is shown.");
            p.Types = trees.Sum(t => t.GetRoot().DescendantNodes().OfType<BaseTypeDeclarationSyntax>().Count());
            Units.Add(new(p, trees));
        }

        var core = Path.GetDirectoryName(typeof(object).Assembly.Location)!;
        var web = Path.Combine(core.Replace("Microsoft.NETCore.App", "Microsoft.AspNetCore.App"));
        var framework = Directory.EnumerateFiles(core, "*.dll").Concat(Directory.Exists(web) && web != core ? Directory.EnumerateFiles(web, "*.dll") : [])
            .Where(f => Path.GetFileName(f) is var n && (n.StartsWith("System") || n.StartsWith("Microsoft") || n is "netstandard.dll" or "mscorlib.dll")).Where(Managed).Select(f => (MetadataReference)MetadataReference.CreateFromFile(f)).ToList();

        var byPath = Units.ToDictionary(u => u.Project.Path, StringComparer.OrdinalIgnoreCase);
        var built = new Dictionary<string, CSharpCompilation?>(StringComparer.OrdinalIgnoreCase);
        CSharpCompilation? Build(string path)
        {
            if (built.TryGetValue(path, out var done)) return done;
            if (!byPath.TryGetValue(path, out var unit)) return null;
            built[path] = null;
            var closure = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            void Close(string p) { if (byPath.TryGetValue(p, out var u)) foreach (var r in u.Project.References) if (closure.Add(r.To)) Close(r.To); }
            Close(path);
            closure.Remove(path);
            var needed = closure.Select(Build).OfType<CSharpCompilation>().Select(c => c.ToMetadataReference());
            var usings = (unit.Project.ImplicitUsings ? unit.Project.Kind is "Web" or "Worker" or "Aspire host" ? Implicit.Concat(ImplicitWeb) : Implicit : []).Concat(unit.Project.GlobalUsings);
            var extra = CSharpSyntaxTree.ParseText(string.Concat(usings.Distinct().Select(u => $"global using {u};\n")), options, "");
            var compilation = CSharpCompilation.Create(unit.Project.Name, unit.Trees.Append(extra), framework.Concat(needed), new CSharpCompilationOptions(OutputKind.DynamicallyLinkedLibrary, allowUnsafe: true));
            foreach (var t in unit.Trees) owners[t!] = compilation;
            return built[path] = compilation;
        }
        foreach (var u in Units) Build(u.Project.Path);

        foreach (var u in Units)
            foreach (var t in u.Trees)
                foreach (var d in t.GetRoot().DescendantNodes().OfType<TypeDeclarationSyntax>())
                    if (Model(t).GetDeclaredSymbol(d) is { } s && !u.Project.IsTest) Types.Add(s);
        calls = Units.Where(u => !u.Project.IsTest).SelectMany(u => u.Trees).SelectMany(t => t.GetRoot().DescendantNodes().OfType<InvocationExpressionSyntax>()).ToLookup(NameOf);
    }

    static bool Managed(string file) { try { System.Reflection.AssemblyName.GetAssemblyName(file); return true; } catch (BadImageFormatException) { return false; } }

    public SemanticModel Model(SyntaxTree tree) => models.GetOrAdd(tree, t => owners[t].GetSemanticModel(t));
    public IEnumerable<InvocationExpressionSyntax> CallsNamed(string name) => calls[name];
    public string At(SyntaxNode node) => $"{solution.Rel(node.SyntaxTree.FilePath)}:{Anchor(node).GetLocation()!.GetLineSpan().StartLinePosition.Line + 1}";
    public string? ProjectOf(SyntaxNode node) => solution.Owner(solution.Rel(node.SyntaxTree.FilePath))?.Name;

    static SyntaxNodeOrToken Anchor(SyntaxNode node) => node switch
    {
        MethodDeclarationSyntax m => m.Identifier,
        LocalFunctionStatementSyntax l => l.Identifier,
        BaseTypeDeclarationSyntax t => t.Identifier,
        InvocationExpressionSyntax { Expression: MemberAccessExpressionSyntax m } => m.Name,
        _ => node,
    };

    public ISymbol? Resolve(SemanticModel model, ExpressionSyntax e)
    {
        var info = model.GetSymbolInfo(e);
        return info.Symbol ?? info.CandidateSymbols.FirstOrDefault(s => s.DeclaringSyntaxReferences.Length > 0) ?? info.CandidateSymbols.FirstOrDefault();
    }

    public static string NameOf(InvocationExpressionSyntax c) => c.Expression switch
    {
        MemberAccessExpressionSyntax m => m.Name.Identifier.ValueText,
        MemberBindingExpressionSyntax b => b.Name.Identifier.ValueText,
        SimpleNameSyntax n => n.Identifier.ValueText,
        _ => "",
    };

    /// <summary>Interfaces and base classes together: an interface from a package that is not loaded is reported as the base class.</summary>
    public static IEnumerable<INamedTypeSymbol> Parents(INamedTypeSymbol type)
    {
        for (var b = type.BaseType; b is not null; b = b.BaseType) yield return b;
        foreach (var i in type.AllInterfaces) yield return i;
    }

    public static HashSet<string> BaseNames(INamedTypeSymbol type) => Parents(type).Select(p => p.Name).ToHashSet();

    public static bool IsMessageInterface(INamedTypeSymbol i) => i.TypeArguments.Length == 1 && i.Name is not ("INotificationHandler" or "IRequestHandler") &&
        (i.Name is "IConsumer" or "IHandleMessages" || i.Name.EndsWith("EventHandler") || i.Name.EndsWith("MessageHandler"));

    public static IMethodSymbol Original(IMethodSymbol m) => (m.ReducedFrom ?? m).OriginalDefinition;
    public static string Key(IMethodSymbol m) => Original(m).ToDisplayString(SymbolDisplayFormat.CSharpErrorMessageFormat);
    public static string Short(IMethodSymbol m) => m.MethodKind == MethodKind.LocalFunction ? m.Name : $"{m.ContainingType?.Name}.{m.Name}";
    public static SyntaxNode? Declaration(IMethodSymbol m) => (Original(m).PartialImplementationPart ?? Original(m)).DeclaringSyntaxReferences.FirstOrDefault()?.GetSyntax();
}

public sealed record CallTo(int To, string At, string? How);
public sealed record Effect(string What, string At);
internal sealed record Seen(IMethodSymbol? To, SyntaxNode Call, string? Text);
public sealed class Method
{
    public required string Name { get; init; }
    public required string At { get; init; }
    public string? Project { get; init; }
    public List<CallTo> Calls { get; } = [];
    public List<Effect> Effects { get; } = [];
}

/// <summary>Follows calls from each entry point through interfaces, registrations and mediator messages.</summary>
public sealed class CallGraph(Code code)
{
    static readonly HashSet<string> Sends = ["Send", "SendAsync", "Publish", "PublishAsync", "InvokeAsync", "Request"];
    static readonly HashSet<string> Reads = ["ToListAsync", "ToArrayAsync", "FirstOrDefaultAsync", "FirstAsync", "SingleOrDefaultAsync", "SingleAsync", "FindAsync", "AnyAsync", "CountAsync", "ToDictionaryAsync"];
    readonly Dictionary<string, int> index = [];
    readonly Dictionary<string, List<(string Impl, string At)>> registered = [];
    readonly Dictionary<string, List<IMethodSymbol>> handlers = [];
    readonly Dictionary<string, List<INamedTypeSymbol>> implementers = [];
    List<(int Id, SyntaxNode Body)> todo = [];
    public List<Method> Methods { get; } = [];

    public void Build(IEnumerable<EntryPoint> entries)
    {
        foreach (var t in code.Types)
        {
            foreach (var i in t.AllInterfaces) Put(implementers, Plain(i), t);
            for (var b = t.BaseType; b is { SpecialType: SpecialType.None }; b = b.BaseType) Put(implementers, Plain(b), t);
            foreach (var i in Code.Parents(t).Where(i => i.TypeArguments.Length > 0 && (i.Name.EndsWith("Handler") || i.Name == "IConsumer")))
                foreach (var h in Members(t).OfType<IMethodSymbol>().Where(m => m.Name is "Handle" or "HandleAsync" or "Consume" && m.Parameters.Length > 0 && Mentions(m.Parameters[0].Type, i.TypeArguments[0])))
                    Put(handlers, i.TypeArguments[0].ToDisplayString(), h);
        }
        foreach (var name in new[] { "AddScoped", "AddTransient", "AddSingleton", "TryAddScoped", "TryAddTransient", "TryAddSingleton", "AddHttpClient" })
            foreach (var c in code.CallsNamed(name)) Register(c);
        foreach (var e in entries)
            foreach (var (node, name) in e.Bodies) e.Roots.Add(Node(code.At(node) + name, name, node));
        while (todo.Count > 0)
        {
            var level = todo;
            todo = [];
            var seen = level.AsParallel().AsOrdered().Select(n => Follow(n.Body).ToList()).ToList();
            foreach (var (next, found) in level.Zip(seen))
                foreach (var s in found) Record(Methods[next.Id], s);
        }
    }

    static IEnumerable<ISymbol> Members(INamedTypeSymbol type) => type.GetMembers().Concat(type.BaseType is { DeclaringSyntaxReferences.Length: > 0 } b ? Members(b.OriginalDefinition) : []);
    static bool Mentions(ITypeSymbol p, ITypeSymbol t) => SymbolEqualityComparer.Default.Equals(p, t) || p is INamedTypeSymbol { TypeArguments: [var a] } && SymbolEqualityComparer.Default.Equals(a, t);
    static string Plain(ITypeSymbol t) => t.OriginalDefinition.ToDisplayString();
    static void Put<T>(Dictionary<string, List<T>> map, string key, T value) { if (!map.TryGetValue(key, out var list)) map[key] = list = []; if (!list.Contains(value)) list.Add(value); }

    void Register(InvocationExpressionSyntax call)
    {
        var model = code.Model(call.SyntaxTree);
        var types = call.Expression is MemberAccessExpressionSyntax { Name: GenericNameSyntax g } ? g.TypeArgumentList.Arguments.Select(a => model.GetTypeInfo(a).Type).ToList() : [];
        types.AddRange(call.ArgumentList.Arguments.Select(a => a.Expression).OfType<TypeOfExpressionSyntax>().Select(t => model.GetTypeInfo(t.Type).Type));
        if (types.Count == 1) types.AddRange(call.ArgumentList.DescendantNodes().OfType<BaseObjectCreationExpressionSyntax>().Take(1).Select(o => model.GetTypeInfo(o).Type));
        if (types is [{ } service, { } impl, ..]) Put(registered, Plain(service), (Plain(impl), code.At(call)));
    }

    int Node(string key, string name, SyntaxNode body)
    {
        if (index.TryGetValue(key, out var id)) return id;
        index[key] = id = Methods.Count;
        Methods.Add(new() { Name = name, At = code.At(body), Project = code.ProjectOf(body) });
        todo.Add((id, body));
        return id;
    }

    void Record(Method from, Seen seen)
    {
        var (to, call, how) = seen;
        if (to is null)
        {
            if (!from.Effects.Any(e => e.What == how)) from.Effects.Add(new(how!, code.At(call)));
            return;
        }
        if (Code.Declaration(to) is not { } body) return;
        var id = Node(Code.Key(to) + code.At(body), Code.Short(Code.Original(to)), body);
        if (!from.Calls.Any(c => c.To == id)) from.Calls.Add(new(id, code.At(call), how));
    }

    IEnumerable<Seen> Follow(SyntaxNode body)
    {
        var model = code.Model(body.SyntaxTree);
        var top = body is CompilationUnitSyntax;
        var nodes = top ? body.ChildNodes().OfType<GlobalStatementSyntax>().SelectMany(s => s.DescendantNodes()) : body.DescendantNodes();
        foreach (var call in nodes.OfType<InvocationExpressionSyntax>().OrderBy(c => c.Span.End))
        {
            if (top && call.Ancestors().Any(a => a is LambdaExpressionSyntax)) continue;
            var name = Code.NameOf(call);
            var target = code.Resolve(model, call) as IMethodSymbol;
            var routed = Sends.Contains(name) ? Routed(call, model, name).ToList() : [];
            foreach (var r in routed) yield return r;
            if (target is null || Code.Declaration(target) is null)
            {
                if (routed.Count == 0 && (Outside(call, target, name, model) ?? Unhandled(call, name, model) ?? InPackage(call, target, name, model)) is { } what) yield return new(null, call, what);
            }
            else if (target.ContainingType?.TypeKind == TypeKind.Interface || target.IsAbstract)
                foreach (var i in Implementations(target, call, model)) yield return i;
            else yield return new(target, call, null);
        }
    }

    IEnumerable<Seen> Implementations(IMethodSymbol target, InvocationExpressionSyntax call, SemanticModel model)
    {
        var service = Plain(target.ContainingType);
        var all = implementers.GetValueOrDefault(service, []).Where(t => !t.IsAbstract && t.TypeKind != TypeKind.Interface).DistinctBy(t => t.ToDisplayString()).ToList();
        var chosen = registered.GetValueOrDefault(service, []).SelectMany(r => all.Where(t => Plain(t) == r.Impl).Select(t => (Type: t, How: $"registered at {r.At}"))).DistinctBy(c => c.Type.ToDisplayString()).ToList();
        if (chosen.Count == 0) chosen = all.Select(t => (t, all.Count == 1 ? "only implementation in the solution" : $"1 of {all.Count} implementations, registration not found")).Take(6).ToList();
        var linked = false;
        foreach (var (type, how) in chosen)
            if (Implementing(type, target) is { } m && Code.Declaration(m) is not null) { yield return new(m, call, how); linked = true; }
        if (!linked) yield return new(null, call, Outside(call, target, target.Name, model) ?? $"{Code.Short(target)} ({(all.Count == 0 ? "no implementation found in the solution" : "implemented in a base class outside the solution")})");
    }

    static IMethodSymbol? Implementing(INamedTypeSymbol type, IMethodSymbol target)
    {
        var wanted = Code.Original(target);
        for (var t = type; t is not null; t = t.BaseType)
        {
            var named = t.GetMembers().OfType<IMethodSymbol>().Where(m => !m.IsAbstract && (m.Name == wanted.Name || m.Name.EndsWith("." + wanted.Name)) && m.Parameters.Length == wanted.Parameters.Length && m.TypeParameters.Length == wanted.TypeParameters.Length).ToList();
            if (named.Count == 1) return named[0];
            if (named.Count > 1) return named.FirstOrDefault(m => m.Parameters.Zip(wanted.Parameters).All(p => p.First.Type.Name == p.Second.Type.Name)) ?? named[0];
        }
        return null;
    }

    IEnumerable<Seen> Routed(InvocationExpressionSyntax call, SemanticModel model, string name)
    {
        if (call.ArgumentList.Arguments.FirstOrDefault()?.Expression is not { } arg || model.GetTypeInfo(arg).Type is not INamedTypeSymbol message) return [];
        var exact = handlers.GetValueOrDefault(message.ToDisplayString()) ?? handlers.GetValueOrDefault(Plain(message));
        var found = exact ?? (name.StartsWith("Publish") ? handlers.Where(h => h.Key.Split('.')[^1] == message.Name).SelectMany(h => h.Value).ToList() : []);
        return found.Select(h => new Seen(h, call, exact is null ? $"handles {message.Name}, matched by type name" : $"handles {message.Name}"));
    }

    static string? Unhandled(InvocationExpressionSyntax call, string name, SemanticModel model) =>
        name is "Send" or "SendAsync" or "InvokeAsync" && call.ArgumentList.Arguments.FirstOrDefault()?.Expression is { } arg ? model.GetTypeInfo(arg).Type switch
        {
            ITypeParameterSymbol => "sends a message whose type is decided at run time",
            INamedTypeSymbol { DeclaringSyntaxReferences.Length: > 0 } m => $"sends {m.Name} (no handler found)",
            _ => null,
        } : null;

    static string? InPackage(InvocationExpressionSyntax call, IMethodSymbol? target, string name, SemanticModel model) =>
        target is null && call.Expression is MemberAccessExpressionSyntax m && model.GetTypeInfo(m.Expression).Type is INamedTypeSymbol { DeclaringSyntaxReferences.Length: > 0 } t ? $"{t.Name}.{name} (defined in a package)" : null;

    static string? Outside(InvocationExpressionSyntax call, IMethodSymbol? target, string name, SemanticModel model)
    {
        var receiver = call.Expression is MemberAccessExpressionSyntax m ? model.GetTypeInfo(m.Expression).Type?.Name ?? "" : "";
        if (name is "SaveChangesAsync" or "SaveChanges") return "saves to the database";
        if (Reads.Contains(name) || name is "ExecuteUpdateAsync" or "ExecuteDeleteAsync" or "ExecuteSqlRawAsync" or "ExecuteSqlInterpolatedAsync") return $"database call ({name})";
        if (receiver == "HttpClient" || target?.ContainingType?.Name == "HttpClientJsonExtensions") return $"HTTP call ({name})";
        if (name is "Publish" or "PublishAsync" or "BasicPublishAsync") return $"publishes a message ({name})";
        if (receiver == "File" && (name.StartsWith("Write") || name.StartsWith("Read") || name is "Delete" or "Copy" or "Move")) return $"file access ({name})";
        return null;
    }
}
