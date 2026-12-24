"""Tests the scanner on two small solutions with known answers. Needs the .NET SDK 8 or later.

Run from any folder: python tests/test_scanner.py
"""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class ScannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name).resolve()
        # The skill can be installed inside a repository whose build settings would break it.
        cls.host = cls.root / "host"
        cls.scripts = cls.host / ".claude" / "skills" / "map" / "scripts"
        shutil.copytree(HERE.parent / "scripts", cls.scripts, ignore=shutil.ignore_patterns("bin", "obj"))
        (cls.host / "Directory.Build.props").write_text("<Project><PropertyGroup><TargetFramework>net48</TargetFramework></PropertyGroup></Project>", "utf-8")
        (cls.host / "Directory.Build.targets").write_text('<Project><Target Name="Stop" BeforeTargets="Build"><Error Text="host target ran" /></Target></Project>', "utf-8")
        (cls.host / "Directory.Packages.props").write_text('<Project><PropertyGroup><ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally></PropertyGroup><ItemGroup><GlobalPackageReference Include="Missing.Package" Version="1.0.0" /></ItemGroup></Project>', "utf-8")
        shutil.copytree(HERE / "fixture", cls.root / "fixture")
        shutil.copytree(HERE / "broken", cls.root / "broken")
        built = subprocess.run(["dotnet", "build", str(cls.scripts / "SolutionMap.csproj"), "-v", "q", "--nologo", "--artifacts-path", str(cls.root / "out")], cwd=cls.host, capture_output=True, text=True)
        assert built.returncode == 0, built.stdout + built.stderr
        cls.fixture = cls.root / "fixture"
        cls.data = cls.page_data(cls.fixture, cls.root / "fixture.html")
        cls.broken = cls.page_data(cls.root / "broken", cls.root / "broken.html")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @classmethod
    def run_tool(cls, *args):
        return subprocess.run(["dotnet", str(cls.root / "out" / "bin" / "SolutionMap" / "debug" / "SolutionMap.dll"), *map(str, args)], capture_output=True, text=True, encoding="utf-8")

    @classmethod
    def page_data(cls, solution, out, *more):
        done = cls.run_tool("page", solution, "--out", out, *more)
        assert done.returncode == 0, done.stderr
        return json.loads(re.search(r'id="data">(.*?)</script>', out.read_text("utf-8"), re.S).group(1))

    def test_the_build_writes_nothing_into_the_skill_folder(self):
        self.assertEqual({p.name for p in self.scripts.iterdir()}, {p.name for p in (HERE.parent / "scripts").iterdir()} - {"bin", "obj"})
        self.assertEqual(len([p for p in self.host.rglob("*") if p.is_file()]), len(list(self.scripts.iterdir())) + 3)

    def project(self, name):
        return next(p for p in self.data["projects"] if p["name"] == name)

    def reached(self, title):
        """Every (method, how, effects) reachable from an entry point."""
        todo = list(next(e for e in self.data["entries"] if e["title"] == title)["roots"])
        seen, how, effects = [], {}, []
        while todo:
            i = todo.pop()
            method = self.data["methods"][i]
            if method["name"] in seen:
                continue
            seen.append(method["name"])
            effects += [x["what"] for x in method["effects"]]
            for call in method["calls"]:
                how[self.data["methods"][call["to"]]["name"]] = call.get("how")
                todo.append(call["to"])
        return seen, how, effects

    def flows(self, *steps, **extra):
        path = self.root / "flows.json"
        flow = {"name": "Book", "steps": list(steps), **extra}
        path.write_text(json.dumps({"flows": [flow]}), "utf-8")
        return path

    def test_projects_references_versions_and_frameworks(self):
        self.assertEqual([p["name"] for p in self.data["projects"]], ["Harbor.Api", "Harbor.Core", "Harbor.Data", "Harbor.Worker", "Harbor.Tests"])
        self.assertEqual([p["kind"] for p in self.data["projects"]], ["Web", "Library", "Library", "Worker", "Tests"])
        self.assertEqual({p["framework"] for p in self.data["projects"]}, {"net10.0"})
        self.assertEqual([(r["to"], r["at"]) for r in self.project("Harbor.Api")["references"]],
                         [("src/Harbor.Core/Harbor.Core.csproj", "src/Harbor.Api/Harbor.Api.csproj:3"), ("src/Harbor.Data/Harbor.Data.csproj", "src/Harbor.Api/Harbor.Api.csproj:4")])
        self.assertEqual(self.project("Harbor.Worker")["packages"], [
            {"name": "MassTransit", "version": "8.3.4", "at": "src/Harbor.Worker/Harbor.Worker.csproj:3"},
            {"name": "Microsoft.Extensions.Hosting", "version": "10.0.1", "at": "src/Harbor.Worker/Harbor.Worker.csproj:4"}])

    def test_entry_points_are_exactly_these(self):
        found = {(e["kind"], e["title"], e["at"]) for e in self.data["entries"]}
        self.assertEqual(found, {
            ("start", "Program (top-level statements)", "src/Harbor.Api/Program.cs:7"),
            ("start", "Program (top-level statements)", "src/Harbor.Worker/Program.cs:6"),
            ("http", "GET /ping", "src/Harbor.Api/Program.cs:21"),
            ("http", "POST /api/Bookings", "src/Harbor.Api/Controllers/BookingsController.cs:11"),
            ("http", "DELETE /api/Bookings/{id:guid}", "src/Harbor.Api/Controllers/BookingsController.cs:18"),
            ("http", "GET /status", "src/Harbor.Api/Controllers/BookingsController.cs:25"),
            ("http", "GET /api/v2/berths", "src/Harbor.Api/Endpoints/BerthEndpoints.cs:10"),
            ("http", "GET /api/v2/berths/{id:int}", "src/Harbor.Api/Endpoints/BerthEndpoints.cs:11"),
            ("http", "GET /Office/Reports/Monthly", "src/Harbor.Api/Areas/Office/ReportsController.cs:11"),
            ("hub", "BerthHub.Watch on /live/berths", "src/Harbor.Api/BerthHub.cs:7"),
            ("job", "ExpiryJob (hosted service)", "src/Harbor.Api/ExpiryJob.cs:7"),
            ("message", "BookingCreated → BookingCreatedConsumer", "src/Harbor.Worker/Program.cs:13"),
        })

    def test_booking_is_followed_to_the_database_the_gateway_and_the_other_service(self):
        seen, how, effects = self.reached("POST /api/Bookings")
        self.assertTrue({"BookingService.BookAsync", "BookingRepository.AddAsync", "CardGateway.ChargeAsync", "BookingCreatedConsumer.Consume", "ReceiptWriter.WriteAsync"} <= set(seen), seen)
        self.assertEqual(how["CardGateway.ChargeAsync"], "registered at src/Harbor.Api/Program.cs:13")
        self.assertIn("handles BookingCreated", how["BookingCreatedConsumer.Consume"])
        self.assertTrue({"saves to the database", "HTTP call (PostAsJsonAsync)", "file access (WriteAllTextAsync)"} <= set(effects), effects)

    def test_unregistered_and_test_implementations_are_not_followed(self):
        seen, _, _ = self.reached("POST /api/Bookings")
        self.assertFalse({"InvoiceGateway.ChargeAsync", "FakeGateway.ChargeAsync"} & set(seen))

    def test_every_location_names_the_symbol_it_claims(self):
        for method in self.data["methods"]:
            path, line = method["at"].rsplit(":", 1)
            text = (self.fixture / path).read_text("utf-8-sig").splitlines()[int(line) - 1]
            if method["name"] not in ("Program", "handler"):
                self.assertIn(method["name"].split(".")[-1], text, method)

    def test_excluded_file_and_unlisted_project(self):
        self.assertEqual(self.project("Harbor.Core")["files"], 4)
        self.assertEqual(self.data["gaps"], ["src/Harbor.Old/Harbor.Old.csproj is on disk but not in the solution."])

    def test_broken_solution_reports_every_fault_and_still_maps_the_rest(self):
        gaps = "\n".join(self.broken["gaps"])
        for part in ("Circular project reference: Good → Loop → Good", "$(NotDefined)", "Torn/Torn.csproj is not valid XML", "Gone/Gone.csproj is listed", "Nowhere/Nowhere.csproj, which does not exist", "HalfWritten.cs has syntax errors"):
            self.assertIn(part, gaps)
        self.assertEqual(len(self.broken["projects"]), 2)
        self.assertEqual(len(self.broken["entries"]), 3)

    def test_markup_in_source_cannot_leave_the_data_block(self):
        html = (self.root / "broken.html").read_text("utf-8")
        self.assertNotIn("<script>document.title", html)
        self.assertNotIn("<img src=x", html)
        self.assertIn("GET /</script><script>document.title='owned'</script>", [e["title"] for e in self.broken["entries"]])

    def test_correct_flow_is_accepted(self):
        good = self.flows({"at": "src/Harbor.Core/BookingService.cs:5", "symbol": "BookingService.BookAsync", "does": "Books."}, {"at": "src/Harbor.Core/BookingService.cs:10", "symbol": "ChargeAsync", "does": "Charges."}, entry="E4")
        data = self.page_data(self.fixture, self.root / "flow.html", "--flows", good)
        self.assertEqual([s["project"] for s in data["flows"][0]["steps"]], ["Harbor.Core", "Harbor.Core"])

    def test_wrong_flows_are_refused_and_no_page_is_written(self):
        ok = {"at": "src/Harbor.Core/BookingService.cs:5", "symbol": "BookingService.BookAsync", "does": "Books."}
        (self.root / "outside.cs").write_text("BookAsync", "utf-8")
        cases = [
            ("'BookAsync' is not on", ({**ok, "at": "src/Harbor.Core/BookingService.cs:6"},), {}),
            ("past the end of the file", ({**ok, "at": "src/Harbor.Core/BookingService.cs:900"},), {}),
            ("src/Nope.cs not found", ({**ok, "at": "src/Nope.cs:1"},), {}),
            ("../outside.cs not found", ({**ok, "at": "../outside.cs:1"},), {}),
            ("does is missing", ({**ok, "does": " "},), {}),
            ("entry E99 does not exist", (ok,), {"entry": "E99"}),
            ("it has no steps", (), {}),
            ("needs at (path:line)", ({**ok, "at": "BookingService"},), {}),
        ]
        for message, steps, extra in cases:
            with self.subTest(message):
                out = self.root / "refused.html"
                done = self.run_tool("page", self.fixture, "--flows", self.flows(*steps, **extra), "--out", out)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertIn(message, done.stderr)
                self.assertFalse(out.exists())

    def test_wrong_input_ends_with_status_2_and_a_reason(self):
        several = self.root / "several"
        several.mkdir(exist_ok=True)
        for name in ("A.sln", "B.slnx"):
            (several / name).write_text("<Solution/>", "utf-8")
        empty = self.root / "empty"
        empty.mkdir(exist_ok=True)
        bad = self.root / "bad.json"
        bad.write_text("{", "utf-8")
        for args, message in [
            ((), "scan  <solution>"),
            (("scan", self.root / "none"), "Not found"),
            (("scan", several), "More than one solution"),
            (("scan", empty), "No projects found"),
            (("scan", self.fixture, "--wrong"), "Unknown option"),
            (("scan", self.fixture, "--project", "Nope"), "No project named Nope"),
            (("trace", self.fixture, "E99"), "No entry point matches"),
            (("page", self.fixture), "needs --out"),
            (("page", self.fixture, "--out", self.root / "x.html", "--flows", bad), "is not valid"),
            (("page", self.fixture, "--out", self.root / "x.html", "--link", "javascript:alert(1)//{file}"), "--link must be"),
        ]:
            with self.subTest(message):
                done = self.run_tool(*args)
                self.assertEqual(done.returncode, 2, done.stdout)
                self.assertIn(message, done.stderr)

    def test_a_file_from_elsewhere_is_not_overwritten(self):
        mine = self.root / "mine.html"
        mine.write_text("<p>keep me</p>", "utf-8")
        self.assertEqual(self.run_tool("page", self.fixture, "--out", mine).returncode, 2)
        self.assertEqual(mine.read_text("utf-8"), "<p>keep me</p>")
        self.assertEqual(self.run_tool("page", self.fixture, "--out", self.root / "fixture.html").returncode, 0)

    def test_other_solution_formats_give_the_same_projects(self):
        names = ["Harbor.Api", "Harbor.Core", "Harbor.Data", "Harbor.Worker", "Harbor.Tests"]
        lines = [f'Project("{{9A19103F-16F7-4668-BE54-9A1E7A4F7556}}") = "{n}", "{"tests" if n.endswith("Tests") else "src"}\\{n}\\{n}.csproj", "{{0}}"\nEndProject' for n in names]
        folder = self.root / "formats"
        shutil.copytree(self.fixture, folder, dirs_exist_ok=True)
        (folder / "Harbor.slnx").unlink()
        (folder / "Old.sln").write_text("\n".join(lines), "utf-8")
        filtered = folder / "Part.slnf"
        filtered.write_text(json.dumps({"solution": {"path": "Old.sln", "projects": ["src\\Harbor.Core\\Harbor.Core.csproj"]}}), "utf-8")
        listed = re.findall(r"^  (Harbor\.\w+) \[", self.run_tool("scan", folder / "Old.sln").stdout, re.M)
        self.assertEqual(listed, names)
        self.assertEqual(re.findall(r"^  (Harbor\.\w+) \[", self.run_tool("scan", filtered).stdout, re.M), ["Harbor.Core"])

    def test_area_controller_is_reachable_by_convention_only_with_an_area_route(self):
        def note(name, routes):
            folder = self.root / name
            shutil.copytree(self.fixture, folder)
            program = folder / "src/Harbor.Api/Program.cs"
            program.write_text(program.read_text("utf-8").replace("app.MapDefaultControllerRoute();", routes), "utf-8")
            data = self.page_data(folder, self.root / f"{name}.html")
            return next(e["note"] for e in data["entries"] if e["title"] == "GET /Office/Reports/Monthly")
        self.assertIn("no route for its area", note("default-only", "app.MapDefaultControllerRoute();"))
        self.assertIn("no conventional route", note("attribute-only", "app.MapControllers();"))
        for name, routes in (("named", 'app.MapAreaControllerRoute("office", "Office", "Office/{controller}/{action}");'),
                             ("token", 'app.MapControllerRoute("areas", "{area:exists}/{controller=Home}/{action=Index}/{id?}");')):
            self.assertIn("assumes the default", note(name, routes))

    def test_lines_prints_each_place_and_marks_the_wrong_ones(self):
        done = self.run_tool("lines", self.fixture, "src/Harbor.Core/BookingService.cs:5", "BookingService.cs:5", "src\\Harbor.Core\\BookingService.cs:5-9")
        self.assertEqual((done.returncode, len(set(done.stdout.splitlines()))), (0, 1))
        self.assertIn("BookAsync(BookingRequest request", done.stdout)
        done = self.run_tool("lines", self.fixture, "Program.cs:1", "BookingService.cs:900", "BookingService.cs:0", "Nothing.cs:1", "../outside.cs:1", "no line")
        self.assertEqual(done.returncode, 1)
        self.assertEqual([l.split()[0] for l in done.stdout.splitlines()], ["WRONG"] * 6)
        self.assertIn("src/Harbor.Worker/Program.cs", done.stdout)

    def test_scanning_twice_gives_the_same_text_and_changes_no_file(self):
        def files():
            return sorted((str(p), p.stat().st_mtime_ns) for p in self.fixture.rglob("*") if p.is_file())
        before = files()
        self.assertEqual(self.run_tool("scan", self.fixture).stdout, self.run_tool("scan", self.fixture).stdout)
        self.assertEqual(files(), before)


if __name__ == "__main__":
    unittest.main()
