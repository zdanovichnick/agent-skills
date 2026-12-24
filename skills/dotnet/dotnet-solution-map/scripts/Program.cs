using System.Reflection;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;

namespace SolutionMap;

public sealed record Step(string? At, string? Symbol, string? Does);
public sealed record Flow(string? Name, string? Why, string? Entry, List<Step>? Steps);
public sealed record Story(string? Summary, List<Flow>? Flows, List<string>? Notes);

public static class Program
{
    const string Marker = "<!-- made by dotnet-solution-map -->";
    const string Usage = """
        scan  <solution>                          projects, entry points and gaps as text
              [--project NAME] [--all]
        trace <solution> <E-id or text>...        the calls behind an entry point
        lines <solution> <file:line>...           the text of each place, to check it before you cite it
        page  <solution> --out FILE.html          the interactive page
              [--flows FLOWS.json] [--link TEMPLATE] [--force]
        """;
    static readonly JsonSerializerOptions Json = new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase, DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull, ReadCommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true };

    static Solution solution = null!;
    static EntryPoints entries = null!;
    static CallGraph graph = null!;

    public static int Main(string[] args)
    {
        Console.OutputEncoding = new UTF8Encoding(false);
        try
        {
            var rest = args.ToList();
            var all = rest.Remove("--all");
            var force = rest.Remove("--force");
            var project = Option(rest, "--project");
            var (flows, link, output) = (Option(rest, "--flows"), Option(rest, "--link"), Option(rest, "--out"));
            if (rest.FirstOrDefault(a => a.StartsWith("--")) is { } unknown) throw new UserError($"Unknown option {unknown}\n{Usage}");
            if (rest.Count < 2 || rest[0] is not ("scan" or "trace" or "lines" or "page")) throw new UserError(Usage);
            if (rest[0] == "trace" && rest.Count < 3) throw new UserError("Name at least one entry point, such as E1.");
            if (rest[0] == "lines" && rest.Count < 3) throw new UserError("Name at least one place, such as src/Shop.Api/Program.cs:12.");
            if (rest[0] == "page" && output is null) throw new UserError("page needs --out FILE.html");
            if (link is not null && !(link.Contains("{file}") && Regex.IsMatch(link, "^(https?|vscode|vscode-insiders|cursor|rider|jetbrains)://"))) throw new UserError("--link must be an http(s) or editor address that contains {file} and {line}.");

            solution = Solution.Load(rest[1]);
            if (rest[0] == "lines") return Lines(rest.Skip(2));
            var code = new Code(solution);
            entries = new EntryPoints(solution, code);
            entries.Scan();
            graph = new CallGraph(code);
            FindCycles();
            return rest[0] switch { "scan" => Scan(project, all), "trace" => Trace(rest.Skip(2)), _ => Page(output!, flows, link, force) };
        }
        catch (UserError e) { Console.Error.WriteLine(e.Message); return 2; }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException) { Console.Error.WriteLine(e.Message); return 2; }
    }

    static string? Option(List<string> args, string name)
    {
        var i = args.IndexOf(name);
        if (i < 0) return null;
        if (i + 1 >= args.Count) throw new UserError($"{name} needs a value.");
        var value = args[i + 1];
        args.RemoveRange(i, 2);
        return value;
    }

    static void FindCycles()
    {
        var byPath = solution.Projects.ToDictionary(p => p.Path, StringComparer.OrdinalIgnoreCase);
        var done = new HashSet<Project>();
        var path = new List<Project>();
        void Visit(Project p)
        {
            if (path.IndexOf(p) is >= 0 and var i) { solution.Gaps.Insert(0, "Circular project reference: " + string.Join(" → ", path.Skip(i).Append(p).Select(x => x.Name)) + "."); return; }
            if (!done.Add(p)) return;
            path.Add(p);
            foreach (var r in p.References) if (byPath.TryGetValue(r.To, out var to)) Visit(to);
            path.RemoveAt(path.Count - 1);
        }
        foreach (var p in solution.Projects) Visit(p);
    }

    static int Scan(string? only, bool all)
    {
        if (only is not null && !solution.Projects.Any(p => p.Name.Equals(only, StringComparison.OrdinalIgnoreCase))) throw new UserError($"No project named {only}.");
        Console.WriteLine($"{solution.Name}  ({solution.File})\nPaths below are relative to {solution.Root}\n\nPROJECTS ({solution.Projects.Count})");
        var names = solution.Projects.ToDictionary(p => p.Path, p => p.Name, StringComparer.OrdinalIgnoreCase);
        foreach (var p in solution.Projects)
            Console.WriteLine($"  {p.Name} [{p.Kind}, {p.Framework ?? "framework not found"}] {p.Files} files, {p.Types} types, {p.Packages.Count} packages{(p.References.Count == 0 ? "" : " -> " + string.Join(", ", p.References.Select(r => names.GetValueOrDefault(r.To, r.To))))}{(p.Runs.Count == 0 ? "" : " ; starts " + string.Join(", ", p.Runs.Select(r => names[r.To])))}");

        Console.WriteLine($"\nENTRY POINTS ({entries.Found.Count}: {string.Join(", ", entries.Found.GroupBy(e => e.Kind).Select(g => $"{g.Count()} {g.Key}"))})");
        foreach (var g in entries.Found.GroupBy(e => e.Project).Where(g => only is null || g.Key.Equals(only, StringComparison.OrdinalIgnoreCase)))
        {
            Console.WriteLine($"  {g.Key}");
            var shown = all || only is not null ? int.MaxValue : 40;
            foreach (var e in g.Take(shown)) Console.WriteLine($"    {e.Id} {e.Kind}: {e.Title}{(e.Handler is null ? "" : "  " + e.Handler)}  {e.At}{Mark(e.Note)}");
            if (g.Count() > shown) Console.WriteLine($"    … {g.Count() - shown} more. Use --project {g.Key}");
        }
        if (entries.Found.Any(e => e.Note == RouteNotes.PrefixUnknown)) Console.WriteLine($"  … at the start of a route: {RouteNotes.PrefixUnknown}");
        if (entries.Found.Any(e => e.Note == RouteNotes.ByConvention)) Console.WriteLine($"  [convention] {RouteNotes.ByConvention}");
        if (entries.Stores.Count > 0) Console.WriteLine($"\nDATABASE CONTEXTS\n{string.Join("\n", entries.Stores.Select(s => $"  {s.Name} ({s.Project})  {s.At}  sets: {(s.Sets.Count == 0 ? "none declared" : string.Join(", ", s.Sets.Take(20)))}{(s.Sets.Count > 20 ? $" and {s.Sets.Count - 20} more" : "")}"))}");
        Console.WriteLine($"\nGAPS ({solution.Gaps.Count})");
        foreach (var g in solution.Gaps.Take(all ? int.MaxValue : 25)) Console.WriteLine($"  - {g}");
        if (!all && solution.Gaps.Count > 25) Console.WriteLine($"  … {solution.Gaps.Count - 25} more. Use --all");
        return 0;
    }

    static string Mark(string? note) => note switch { null or RouteNotes.PrefixUnknown => "", RouteNotes.ByConvention => "  [convention]", _ => $"  [{note}]" };

    static int Trace(IEnumerable<string> wanted)
    {
        var chosen = new List<EntryPoint>();
        foreach (var w in wanted)
        {
            var found = entries.Found.Where(e => e.Id.Equals(w, StringComparison.OrdinalIgnoreCase)).ToList();
            if (found.Count == 0) found = entries.Found.Where(e => e.Title.Equals(w, StringComparison.OrdinalIgnoreCase)).ToList();
            if (found.Count == 0) found = entries.Found.Where(e => e.Title.Contains(w, StringComparison.OrdinalIgnoreCase)).ToList();
            if (found.Count == 0) throw new UserError($"No entry point matches {w}. Run scan to list them.");
            if (found.Count > 8) throw new UserError($"{found.Count} entry points match {w}. Use an E-id.");
            chosen.AddRange(found);
        }
        graph.Build(chosen);
        foreach (var e in chosen)
        {
            Console.WriteLine($"{e.Id} {e.Kind}: {e.Title}  {e.At}{(e.Note is null ? "" : "  [" + e.Note + "]")}");
            var lines = 0;
            var shown = new HashSet<int>();
            foreach (var r in e.Roots) Print(r, 1, null, shown, ref lines);
            if (e.Roots.Count == 0) Console.WriteLine("  no code found to follow");
            Console.WriteLine();
        }
        return 0;
    }

    static void Print(int id, int depth, CallTo? via, HashSet<int> shown, ref int lines)
    {
        if (++lines > 150) { if (lines == 151) Console.WriteLine("  … cut at 150 lines. Open the page for the rest."); return; }
        var m = graph.Methods[id];
        var pad = new string(' ', depth * 2);
        Console.WriteLine($"{pad}{m.Name}  {m.At}  ({m.Project ?? "shared file"}){(via is null ? "" : $"  called at {via.At}")}{(via?.How is null ? "" : $"  [{via.How}]")}{(shown.Contains(id) && m.Calls.Count + m.Effects.Count > 0 ? "  (shown above)" : "")}");
        if (!shown.Add(id)) return;
        if (depth >= 8 && m.Calls.Count > 0) Console.WriteLine($"{pad}  … {m.Calls.Count} more calls below");
        else foreach (var c in m.Calls) Print(c.To, depth + 1, c, shown, ref lines);
        foreach (var x in m.Effects) Console.WriteLine($"{pad}  * {x.What}  {x.At}");
    }

    static int Lines(IEnumerable<string> places)
    {
        List<string>? files = null;
        var wrong = 0;
        foreach (var place in places)
        {
            var at = Regex.Match(place.Replace('\\', '/'), @"^(.+?):([1-9]\d{0,6})(-\d+)?$");
            if (!at.Success) { wrong++; Console.WriteLine($"WRONG {place}: use file:line"); continue; }
            files ??= Solution.Files(solution.Root, 12).Select(solution.Rel).ToList();
            var name = at.Groups[1].Value;
            var found = files.Where(f => f.Equals(name, StringComparison.OrdinalIgnoreCase)).ToList();
            if (found.Count == 0) found = files.Where(f => f.EndsWith("/" + name, StringComparison.OrdinalIgnoreCase)).ToList();
            var text = found.Count != 1 ? null : File.ReadLines(Path.Combine(solution.Root, found[0])).Skip(int.Parse(at.Groups[2].Value) - 1).FirstOrDefault();
            if (text is null) wrong++;
            Console.WriteLine(found.Count switch
            {
                0 => $"WRONG {place}: no such file",
                > 1 => $"WRONG {place}: {found.Count} files have this name. Give the path: {string.Join(", ", found.Take(4))}",
                _ when text is null => $"WRONG {place}: past the end of the file",
                _ => $"{found[0]}:{at.Groups[2].Value}  {(text.Trim() is { Length: > 160 } t ? t[..160] + "…" : text.Trim() is "" ? "(empty line)" : text.Trim())}",
            });
        }
        return wrong == 0 ? 0 : 1;
    }

    static int Page(string output, string? flowsFile, string? link, bool force)
    {
        output = Path.GetFullPath(output);
        if (File.Exists(output) && !force && !File.ReadLines(output).Take(3).Any(l => l.Contains(Marker))) throw new UserError($"{output} exists and was not made by this tool. Choose another name or add --force.");
        graph.Build(entries.Found);
        var story = new Story(null, [], []);
        if (flowsFile is not null)
        {
            try { story = JsonSerializer.Deserialize<Story>(File.ReadAllText(flowsFile), Json) ?? story; }
            catch (JsonException e) { throw new UserError($"{flowsFile} is not valid: {e.Message}"); }
            var wrong = Check(story);
            if (wrong.Count > 0)
            {
                Console.Error.WriteLine($"No page was written. {wrong.Count} problem(s) in {Path.GetFileName(flowsFile)}:\n  " + string.Join("\n  ", wrong));
                return 1;
            }
        }
        var data = JsonSerializer.Serialize(new
        {
            solution.Name, solution.File, Link = link, Date = DateTime.Now.ToString("yyyy-MM-dd"), solution.Projects, Entries = entries.Found, graph.Methods, entries.Stores, solution.Gaps, story.Summary,
            Flows = (story.Flows ?? []).Select(f => new { f.Name, f.Why, f.Entry, Steps = f.Steps!.Select(s => new { s.At, s.Symbol, s.Does, Project = solution.Owner(s.At![..s.At!.LastIndexOf(':')])?.Name }) }),
            story.Notes,
        }, Json).Replace("<", "\\u003c");
        using var reader = new StreamReader(Assembly.GetExecutingAssembly().GetManifestResourceStream("page.html")!);
        var html = reader.ReadToEnd().Replace("__MARKER__", Marker).Replace("__TITLE__", System.Net.WebUtility.HtmlEncode(solution.Name)).Replace("__DATA__", data);
        File.WriteAllText(output, html, new UTF8Encoding(false));
        var steps = (story.Flows ?? []).Sum(f => f.Steps!.Count);
        Console.WriteLine($"Wrote {output} ({html.Length / 1024} KB): {solution.Projects.Count} projects, {entries.Found.Count} entry points, {story.Flows?.Count ?? 0} flows, {steps} flow steps checked against the source, {solution.Gaps.Count} gaps.");
        return 0;
    }

    static List<string> Check(Story story)
    {
        var wrong = new List<string>();
        var places = entries.Found.Select(e => (e.At, Name: e.Title)).Concat(graph.Methods.Select(m => (m.At, m.Name))).ToHashSet();
        foreach (var (flow, n) in (story.Flows ?? []).Select((f, i) => (f, i + 1)))
        {
            var label = $"flow {n} ({flow.Name ?? "no name"})";
            if (string.IsNullOrWhiteSpace(flow.Name)) wrong.Add($"{label}: name is missing");
            if (flow.Entry is not null && !entries.Found.Any(e => e.Id == flow.Entry)) wrong.Add($"{label}: entry {flow.Entry} does not exist");
            if (flow.Steps is not { Count: > 0 }) { wrong.Add($"{label}: it has no steps"); continue; }
            foreach (var (s, k) in flow.Steps.Select((s, i) => (s, i + 1)))
            {
                var where = $"{label} step {k}";
                if (string.IsNullOrWhiteSpace(s.Does)) wrong.Add($"{where}: does is missing");
                if (Regex.Match(s.At ?? "", @"^([^:]+):(\d+)$") is not { Success: true } at || string.IsNullOrWhiteSpace(s.Symbol)) { wrong.Add($"{where}: needs at (path:line) and symbol"); continue; }
                var file = Path.GetFullPath(Path.Combine(solution.Root, at.Groups[1].Value));
                if (Path.GetRelativePath(solution.Root, file).StartsWith("..") || !File.Exists(file)) { wrong.Add($"{where}: {at.Groups[1].Value} not found"); continue; }
                var text = File.ReadLines(file).Skip(Math.Max(0, int.Parse(at.Groups[2].Value) - 1)).FirstOrDefault();
                if (places.Contains((s.At!, s.Symbol!))) continue;
                var word = Regex.Replace(s.Symbol!, @"[<(].*$", "").Split('.')[^1].Trim();
                if (text is null || word.Length == 0 || !Regex.IsMatch(text, $@"(?<!\w){Regex.Escape(word)}(?!\w)")) wrong.Add($"{where}: '{word}' is not on {s.At}. That line is: {(text is null ? "past the end of the file" : text.Trim() is { Length: > 90 } t ? t[..90] + "…" : text.Trim())}");
            }
        }
        return wrong;
    }
}

/// <summary>What the scanner says about a route it cannot fully prove.</summary>
static class RouteNotes
{
    public const string PrefixUnknown = "The start of this route is set where the scanner cannot follow it (a framework call or reflection).";
    public const string ByConvention = "No route attribute. The path assumes the default {controller}/{action} convention.";
    const string NoConvention = "No route attribute, and no conventional route is registered in this solution. It may not be reachable.";
    const string NoAreaRoute = "No route attribute, and no route for its area was found in this solution. It may not be reachable.";
    static readonly string[] Registrations = ["MapControllerRoute", "MapAreaControllerRoute", "MapDefaultControllerRoute", "MapDynamicControllerRoute", "MapAreaRoute", "UseMvc", "UseMvcWithDefaultRoute", "MapRoute", "MapHttpRoute"];

    /// <summary>An action in an area matches only when the route supplies an area value.</summary>
    public static string Conventional(Code code, string? area)
    {
        var found = Registrations.SelectMany(code.CallsNamed).Select(c => c.ToString()).ToList();
        if (found.Count == 0) return NoConvention;
        return area is null || found.Any(c => c.Contains("area", StringComparison.OrdinalIgnoreCase) || c.Contains("MapDynamicControllerRoute")) ? ByConvention : NoAreaRoute;
    }
}
