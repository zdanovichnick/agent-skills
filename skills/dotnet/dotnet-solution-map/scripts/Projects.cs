using System.Text.Json;
using System.Text.RegularExpressions;
using System.Xml;
using System.Xml.Linq;

namespace SolutionMap;

public sealed class UserError(string message) : Exception(message);

public sealed record ProjectRef(string To, string At, bool Conditional);
public sealed record PackageRef(string Name, string? Version, string At);

public sealed class Project
{
    public required string Name { get; init; }
    public required string Path { get; init; }
    public string Kind { get; set; } = "Library";
    public string? Framework { get; set; }
    public bool IsTest { get; set; }
    public List<ProjectRef> References { get; } = [];
    public List<ProjectRef> Runs { get; } = [];
    public List<PackageRef> Packages { get; } = [];
    public int Files { get; set; }
    public int Types { get; set; }
    internal string FullPath = "";
    internal string Dir = "";
    internal List<string> Sources = [];
    internal List<string> Pages = [];
    internal bool ImplicitUsings;
    internal List<string> GlobalUsings = [];
    internal bool IsCSharp => FullPath.EndsWith(".csproj", StringComparison.OrdinalIgnoreCase);
}

/// <summary>Reads solution and project files as XML and text. MSBuild is never evaluated or run.</summary>
public sealed class Solution
{
    static readonly string[] SkippedFolders = ["bin", "obj", "node_modules", ".git", ".vs", "packages", "artifacts"];
    static readonly EnumerationOptions Walk = new() { IgnoreInaccessible = true, AttributesToSkip = FileAttributes.ReparsePoint };

    public string Name { get; private set; } = "";
    public string File { get; private set; } = "";
    public List<Project> Projects { get; } = [];
    public List<string> Gaps { get; } = [];
    internal string Root = "";
    string home = "";

    internal string Rel(string full) => System.IO.Path.GetRelativePath(Root, full).Replace('\\', '/');

    internal Project? Owner(string relativeFile) => Projects
        .Where(p => FolderOf(p) is var f && (f == "" || relativeFile.StartsWith(f + "/", StringComparison.OrdinalIgnoreCase)))
        .MaxBy(p => FolderOf(p).Length);

    static string FolderOf(Project p) => p.Path.Contains('/') ? p.Path[..p.Path.LastIndexOf('/')] : "";

    public static Solution Load(string target)
    {
        var full = System.IO.Path.GetFullPath(target);
        if (Directory.Exists(full)) full = PickSolution(full);
        else if (!System.IO.File.Exists(full)) throw new UserError($"Not found: {target}");

        var solution = new Solution { Name = System.IO.Path.GetFileNameWithoutExtension(full) };
        if (Directory.Exists(full)) solution.Name = new DirectoryInfo(full).Name;
        var paths = ProjectPaths(full).Select(System.IO.Path.GetFullPath).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
        if (paths.Count == 0) throw new UserError($"No projects found in {target}");

        var start = Directory.Exists(full) ? full : System.IO.Path.GetDirectoryName(full)!;
        solution.Root = RepositoryRoot(start) ?? CommonFolder(paths.Select(p => System.IO.Path.GetDirectoryName(p)!).Append(start));
        solution.File = solution.Rel(full);

        solution.home = start;

        foreach (var path in paths)
        {
            if (!System.IO.File.Exists(path)) { solution.Gaps.Add($"{solution.Rel(path)} is listed in the solution but the file does not exist."); continue; }
            try { solution.Projects.Add(solution.Read(path)); }
            catch (XmlException e) { solution.Gaps.Add($"{solution.Rel(path)} is not valid XML (line {e.LineNumber}) and was skipped."); }
        }
        if (solution.Projects.Count == 0) throw new UserError("None of the listed projects could be read.");
        solution.CheckReferences();
        solution.FindUnlisted(start);
        solution.FindSources();
        return solution;
    }

    static string PickSolution(string folder)
    {
        var found = Directory.EnumerateFiles(folder).Where(f => f.EndsWith(".sln", StringComparison.OrdinalIgnoreCase) || f.EndsWith(".slnx", StringComparison.OrdinalIgnoreCase)).Order().ToList();
        if (found.Count > 1) throw new UserError("More than one solution here. Name one of:\n  " + string.Join("\n  ", found.Select(System.IO.Path.GetFileName)));
        if (found.Count == 1) return found[0];
        var deeper = Files(folder, 3).Where(f => f.EndsWith(".sln", StringComparison.OrdinalIgnoreCase) || f.EndsWith(".slnx", StringComparison.OrdinalIgnoreCase)).Order().ToList();
        if (deeper.Count == 1) return deeper[0];
        if (deeper.Count > 1) throw new UserError("No solution in this folder, several below it. Name one of:\n  " + string.Join("\n  ", deeper.Select(f => System.IO.Path.GetRelativePath(folder, f))));
        return folder;
    }

    static IEnumerable<string> ProjectPaths(string file)
    {
        if (Directory.Exists(file)) return Files(file, 12).Where(IsProject).Order();
        var dir = System.IO.Path.GetDirectoryName(file)!;
        string At(string p) => System.IO.Path.Combine(dir, p.Replace('\\', System.IO.Path.DirectorySeparatorChar));
        try
        {
            switch (System.IO.Path.GetExtension(file).ToLowerInvariant())
            {
                case ".slnx":
                    return XDocument.Load(file).Descendants().Where(e => e.Name.LocalName == "Project").Select(e => (string?)e.Attribute("Path") ?? "").Where(IsProject).Select(At).ToList();
                case ".slnf":
                    using (var json = JsonDocument.Parse(System.IO.File.ReadAllText(file)))
                    {
                        var node = json.RootElement.GetProperty("solution");
                        var home = System.IO.Path.GetDirectoryName(At(node.GetProperty("path").GetString()!))!;
                        return node.GetProperty("projects").EnumerateArray().Select(p => System.IO.Path.Combine(home, p.GetString()!.Replace('\\', System.IO.Path.DirectorySeparatorChar))).ToList();
                    }
                case ".sln":
                    return Regex.Matches(System.IO.File.ReadAllText(file), "^\\s*Project\\(\"[^\"]*\"\\)\\s*=\\s*\"[^\"]*\",\\s*\"([^\"]+)\"", RegexOptions.Multiline).Select(m => m.Groups[1].Value).Where(IsProject).Select(At).ToList();
                default:
                    return IsProject(file) ? [file] : throw new UserError("Give a .sln, .slnx, .slnf or .csproj file, or a folder.");
            }
        }
        catch (Exception e) when (e is XmlException or JsonException or KeyNotFoundException or InvalidOperationException)
        {
            throw new UserError($"{System.IO.Path.GetFileName(file)} could not be read: {e.Message}");
        }
    }

    static bool IsProject(string p) => p.EndsWith(".csproj", StringComparison.OrdinalIgnoreCase) || p.EndsWith(".fsproj", StringComparison.OrdinalIgnoreCase) || p.EndsWith(".vbproj", StringComparison.OrdinalIgnoreCase);

    internal static IEnumerable<string> Files(string folder, int depth)
    {
        foreach (var f in Directory.EnumerateFiles(folder, "*", Walk)) yield return f;
        if (depth == 0) yield break;
        foreach (var d in Directory.EnumerateDirectories(folder, "*", Walk))
        {
            if (SkippedFolders.Contains(System.IO.Path.GetFileName(d), StringComparer.OrdinalIgnoreCase)) continue;
            foreach (var f in Files(d, depth - 1)) yield return f;
        }
    }

    static string? RepositoryRoot(string dir)
    {
        for (var d = new DirectoryInfo(dir); d is not null; d = d.Parent)
            if (System.IO.Path.Exists(System.IO.Path.Combine(d.FullName, ".git"))) return d.FullName;
        return null;
    }

    static string CommonFolder(IEnumerable<string> dirs) => dirs.Aggregate((a, b) =>
    {
        while (!(b + System.IO.Path.DirectorySeparatorChar).StartsWith(a.TrimEnd(System.IO.Path.DirectorySeparatorChar) + System.IO.Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
            a = System.IO.Path.GetDirectoryName(a) ?? throw new UserError("The projects are on different drives.");
        return a;
    });

    Project Read(string path)
    {
        var own = XDocument.Load(path, LoadOptions.SetLineInfo);
        var props = Nearest(path, "Directory.Build.props");
        var central = Nearest(path, "Directory.Packages.props");
        var docs = new List<(XDocument Doc, string File)> { (own, path) };
        if (props is not null) docs.Add((XDocument.Load(props, LoadOptions.SetLineInfo), props));
        var settings = docs.Select(d => d.Doc).ToList();
        if (central is not null) settings.Add(XDocument.Load(central));

        string? Prop(string name)
        {
            foreach (var doc in settings)
            {
                string? value = null;
                foreach (var e in doc.Descendants().Where(e => e.Name.LocalName == name && e.Parent?.Name.LocalName == "PropertyGroup"))
                    value = e.Value.Trim().Replace($"$({name})", value ?? "");
                if (value is { Length: > 0 }) return Fill(value, name);
            }
            return null;
        }
        string Fill(string text, string? asked = null) => Regex.Replace(text, @"\$\((\w+)\)", m => m.Groups[1].Value == asked ? m.Value : m.Groups[1].Value switch
        {
            "SolutionDir" => home + "/",
            "MSBuildProjectDirectory" => System.IO.Path.GetDirectoryName(path)!,
            var other => Prop(other) ?? m.Value,
        });
        IEnumerable<(XElement Item, string File)> Items(string name) => docs.SelectMany(d => d.Doc.Descendants().Where(e => e.Name.LocalName == name && e.Attribute("Include") is not null).Select(e => (e, d.File)));
        string Line(XElement e, string file) => $"{Rel(file)}:{((IXmlLineInfo)e).LineNumber}";

        var dir = System.IO.Path.GetDirectoryName(path)!;
        var project = new Project { Name = System.IO.Path.GetFileNameWithoutExtension(path), Path = Rel(path), FullPath = path, Dir = dir };
        foreach (var (item, file) in Items("ProjectReference"))
        {
            var raw = Fill(((string)item.Attribute("Include")!).Replace("$(MSBuildThisFileDirectory)", ""));
            if (raw.Contains("$(")) { Gaps.Add($"{Line(item, file)} references {raw}; the MSBuild variable was not resolved."); continue; }
            foreach (var one in raw.Split(';', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
            {
                var to = System.IO.Path.GetFullPath(System.IO.Path.Combine(System.IO.Path.GetDirectoryName(file)!, one.Replace('\\', System.IO.Path.DirectorySeparatorChar)));
                project.References.Add(new(Rel(to), Line(item, file), item.AncestorsAndSelf().Any(a => a.Attribute("Condition") is not null)));
            }
        }

        var versions = central is null ? [] : XDocument.Load(central).Descendants().Where(e => e.Name.LocalName == "PackageVersion" && e.Attribute("Include") is not null)
            .GroupBy(e => (string)e.Attribute("Include")!, StringComparer.OrdinalIgnoreCase).ToDictionary(g => g.Key, g => (string?)g.Last().Attribute("Version"), StringComparer.OrdinalIgnoreCase);
        foreach (var (item, file) in Items("PackageReference"))
        {
            var name = (string)item.Attribute("Include")!;
            var version = (string?)item.Attribute("Version") ?? (string?)item.Attribute("VersionOverride") ?? item.Elements().FirstOrDefault(e => e.Name.LocalName == "Version")?.Value ?? versions.GetValueOrDefault(name);
            project.Packages.Add(new(name, version, Line(item, file)));
        }
        var legacy = System.IO.Path.Combine(dir, "packages.config");
        if (System.IO.File.Exists(legacy))
            foreach (var e in XDocument.Load(legacy, LoadOptions.SetLineInfo).Descendants("package"))
                project.Packages.Add(new((string?)e.Attribute("id") ?? "?", (string?)e.Attribute("version"), Line(e, legacy)));

        var sdks = string.Join(';', own.Root!.Attributes("Sdk").Select(a => a.Value).Concat(own.Descendants().Where(e => e.Name.LocalName == "Sdk").Select(e => (string?)e.Attribute("Name") ?? "")).Concat(own.Descendants().Where(e => e.Name.LocalName == "Import").Select(e => (string?)e.Attribute("Sdk") ?? "")));
        project.Framework = Prop("TargetFrameworks")?.Trim(';') ?? Prop("TargetFramework") ?? Prop("TargetFrameworkVersion");
        project.ImplicitUsings = Prop("ImplicitUsings") is { } iu && (iu.Equals("enable", StringComparison.OrdinalIgnoreCase) || iu.Equals("true", StringComparison.OrdinalIgnoreCase));
        project.GlobalUsings = Items("Using").Where(u => u.Item.Attribute("Alias") is null).Select(u => ((string?)u.Item.Attribute("Static") == "true" ? "static " : "") + (string)u.Item.Attribute("Include")!).ToList();
        bool True(string name) => "true".Equals(Prop(name), StringComparison.OrdinalIgnoreCase);
        bool Uses(string prefix) => project.Packages.Any(p => p.Name.StartsWith(prefix, StringComparison.OrdinalIgnoreCase));
        project.IsTest = True("IsTestProject") || sdks.Contains("MSTest.Sdk") || Uses("Microsoft.NET.Test.Sdk") || Uses("xunit.v3") || Uses("xunit.runner") || Uses("NUnit3TestAdapter") || Uses("MSTest.TestAdapter") || Uses("TUnit");
        var exe = Prop("OutputType") is { } o && o.EndsWith("Exe", StringComparison.OrdinalIgnoreCase);
        project.Kind = project.IsTest ? "Tests"
            : sdks.Contains("Aspire.AppHost") || True("IsAspireHost") || Uses("Aspire.Hosting.AppHost") ? "Aspire host"
            : True("UseMaui") ? "MAUI app"
            : Prop("AzureFunctionsVersion") is not null ? "Azure Functions"
            : sdks.Contains("BlazorWebAssembly") ? "Blazor WebAssembly"
            : sdks.Contains("Sdk.Worker") ? "Worker"
            : sdks.Contains("Sdk.Web") && !"Library".Equals(Prop("OutputType"), StringComparison.OrdinalIgnoreCase) ? "Web"
            : own.Descendants().Any(e => e.Name.LocalName == "ProjectTypeGuids" && e.Value.Contains("349c5851-65df-11da-9384-00065b846f21", StringComparison.OrdinalIgnoreCase)) ? "Web"
            : exe && (True("UseWPF") || True("UseWindowsForms")) ? "Desktop"
            : exe ? "Console" : "Library";

        var sdkStyle = sdks.Length > 0;
        var removed = own.Descendants().Where(e => e.Name.LocalName == "Compile" && e.Attribute("Remove") is not null).SelectMany(e => ((string)e.Attribute("Remove")!).Split(';')).ToList();
        var included = own.Descendants().Where(e => e.Name.LocalName == "Compile" && e.Attribute("Include") is not null).SelectMany(e => ((string)e.Attribute("Include")!).Split(';')).ToList();
        project.Sources = sdkStyle && !"false".Equals(Prop("EnableDefaultCompileItems"), StringComparison.OrdinalIgnoreCase) ? Matches(dir, "**/*.cs").ToList() : [];
        foreach (var r in removed) { var gone = Matches(dir, r).ToHashSet(StringComparer.OrdinalIgnoreCase); project.Sources.RemoveAll(gone.Contains); }
        project.Sources = project.Sources.Concat(included.SelectMany(i => Matches(dir, i))).Distinct(StringComparer.OrdinalIgnoreCase).Order(StringComparer.OrdinalIgnoreCase).ToList();
        project.Pages = Files(dir, 12).Where(f => f.EndsWith(".cshtml", StringComparison.OrdinalIgnoreCase) || f.EndsWith(".razor", StringComparison.OrdinalIgnoreCase)).Order(StringComparer.OrdinalIgnoreCase).ToList();
        return project;
    }

    static IEnumerable<string> Matches(string dir, string pattern)
    {
        pattern = pattern.Trim().Replace('\\', '/').Replace("$(MSBuildThisFileDirectory)", "");
        if (pattern.Length == 0 || pattern.Contains("$(")) yield break;
        while (pattern.StartsWith("../")) { pattern = pattern[3..]; dir = System.IO.Path.GetDirectoryName(dir) ?? dir; }
        var star = pattern.IndexOf('*');
        if (star < 0)
        {
            var one = System.IO.Path.GetFullPath(System.IO.Path.Combine(dir, pattern));
            if (one.EndsWith(".cs", StringComparison.OrdinalIgnoreCase) && System.IO.File.Exists(one)) yield return one;
            yield break;
        }
        var slash = pattern.LastIndexOf('/', star);
        if (slash > 0) { dir = System.IO.Path.Combine(dir, pattern[..slash]); pattern = pattern[(slash + 1)..]; }
        if (!Directory.Exists(dir)) yield break;
        var regex = new Regex("^" + Regex.Escape(pattern).Replace(@"\*\*/", "(.*/)?").Replace(@"\*\*", ".*").Replace(@"\*", "[^/]*") + "$", RegexOptions.IgnoreCase);
        foreach (var f in Files(dir, 12))
            if (f.EndsWith(".cs", StringComparison.OrdinalIgnoreCase) && regex.IsMatch(System.IO.Path.GetRelativePath(dir, f).Replace('\\', '/'))) yield return f;
    }

    string? Nearest(string path, string name)
    {
        for (var d = new DirectoryInfo(System.IO.Path.GetDirectoryName(path)!); d is not null; d = d.Parent)
        {
            var file = System.IO.Path.Combine(d.FullName, name);
            if (System.IO.File.Exists(file)) return file;
            if (d.FullName.Equals(Root, StringComparison.OrdinalIgnoreCase)) return null;
        }
        return null;
    }

    void CheckReferences()
    {
        var known = Projects.Select(p => p.Path).ToHashSet(StringComparer.OrdinalIgnoreCase);
        foreach (var p in Projects)
            foreach (var r in p.References.Where(r => !known.Contains(r.To)))
                Gaps.Add($"{r.At} references {r.To}, which {(System.IO.File.Exists(System.IO.Path.Combine(Root, r.To)) ? "exists but is not in the solution" : "does not exist")}.");
        foreach (var p in Projects.Where(p => !p.IsCSharp))
            Gaps.Add($"{p.Path} is not a C# project. Its references are shown, its code is not read.");
    }

    void FindUnlisted(string start)
    {
        var known = Projects.Select(p => p.FullPath).ToHashSet(StringComparer.OrdinalIgnoreCase);
        foreach (var f in Files(start, 6).Where(IsProject).Where(f => !known.Contains(f)).Order())
            if (!Gaps.Any(g => g.StartsWith(Rel(f) + " "))) Gaps.Add($"{Rel(f)} is on disk but not in the solution.");
    }

    void FindSources()
    {
        foreach (var p in Projects)
        {
            var nested = Projects.Where(o => o != p && o.Dir.Length > p.Dir.Length && o.Dir.StartsWith(p.Dir + System.IO.Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase)).Select(o => o.Dir + System.IO.Path.DirectorySeparatorChar).ToList();
            bool Nested(string f) => nested.Any(n => f.StartsWith(n, StringComparison.OrdinalIgnoreCase));
            p.Sources.RemoveAll(Nested);
            p.Pages.RemoveAll(Nested);
            if (!p.IsCSharp) p.Sources = [];
            p.Files = p.Sources.Count;
        }
    }
}
