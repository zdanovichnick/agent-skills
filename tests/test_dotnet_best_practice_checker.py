import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / 'skills/dotnet/dotnet-best-practice-checker'
RULES = SKILL / 'references/rules'
FIXTURE = SKILL / 'examples/scanner-smoke.cs'


class DotnetBestPracticeCheckerTests(unittest.TestCase):
    def test_rule_index_links_cover_every_rule_once(self):
        index = re.findall(r'^\| \[([A-Z]+-\d+)\]\(([^#]+)#([^)]*)\)',
                           (SKILL / 'SKILL.md').read_text(encoding='utf-8'), re.MULTILINE)
        seen = set()
        for rule_id, path, anchor in index:
            self.assertNotIn(rule_id, seen)
            self.assertIn(f'<a id="{anchor}"></a>\n## {rule_id} ·',
                          (SKILL / path).read_text(encoding='utf-8'))
            seen.add(rule_id)
        defined = [rule_id for rule_file in RULES.glob('*.md')
                   for rule_id in re.findall(r'^## ([A-Z]+-\d+) ·',
                                             rule_file.read_text(encoding='utf-8'), re.MULTILINE)]
        self.assertEqual(set(defined), seen)
        self.assertEqual(len(defined), len(seen))

    @unittest.skipUnless(shutil.which('rg'), 'ripgrep is needed for the pattern smoke check')
    def test_search_patterns_on_small_and_large_fixtures(self):
        rules = {}
        for rule_file in RULES.glob('*.md'):
            sections = re.split(r'^## ([A-Z]+-\d+) ·', rule_file.read_text(encoding='utf-8'),
                                flags=re.MULTILINE)
            rules.update(zip(sections[1::2], sections[2::2], strict=True))

        def search(rule_id, folder):
            patterns = re.findall(r'^- Find.*?: `([^`]+)`', rules[rule_id], flags=re.MULTILINE)
            if not patterns:
                return ''
            command = ['rg', '--multiline', '--with-filename', '--line-number', '--no-heading',
                       '--color', 'never', '--glob', '*.cs']
            for pattern in patterns:
                command.extend(['-e', pattern])
            result = subprocess.run([*command, '.'], cwd=folder, capture_output=True,
                                    encoding='utf-8', check=False)
            self.assertIn(result.returncode, (0, 1), f'{rule_id}: {result.stderr}')
            return result.stdout

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            shutil.copyfile(FIXTURE, folder / FIXTURE.name)
            for rule_id in rules:
                with self.subTest(rule_id=rule_id):
                    search(rule_id, folder)
            self.assertIn('pending.Result', search('ASYNC-2', folder))
            self.assertIn('new Outcome(42).Result', search('ASYNC-2', folder))
            self.assertIn('WrappedReadAsync', search('ASYNC-3', folder))
            self.assertIn('_ = (WrappedReadAsync', search('ASYNC-4', folder))
            self.assertIn('/* swallowed */', search('ERR-1', folder))
            self.assertIn('value!.Length', search('NULL-1', folder))

            for n in range(36):
                project = folder / ('Library' if n % 2 else 'Web')
                project.mkdir(exist_ok=True)
                (project / f'Example{n}.cs').write_text('int Read(Task<int> task) => task.Result;\n',
                                                        encoding='utf-8')
            matches = search('ASYNC-2', folder).splitlines()
            self.assertGreater(len(matches), 25)
            self.assertTrue(any('Library' in hit for hit in matches))
            self.assertTrue(any('Web' in hit for hit in matches))


if __name__ == '__main__':
    unittest.main()
