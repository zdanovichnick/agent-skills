import json
import tempfile
import unittest
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile

from tools import skills


class SkillsTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.catalog = {'schema_version': 1, 'edition': 'public', 'skills': []}
        copyfile(skills.ROOT / 'catalog.schema.json', self.root / 'catalog.schema.json')

    def write(self, path, content):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding='utf-8')

    def load(self, edition=None):
        self.write('catalog.json', json.dumps(self.catalog))
        return skills.load_catalog(self.root, edition)

    def add_skill(self, tier='free'):
        entry = {
            'id': 'fixture-skill', 'name': 'Fixture skill', 'category': 'fixtures',
            'summary': 'A synthetic test entry.', 'tier': tier, 'status': 'available',
            'license': 'MIT' if tier == 'free' else 'Proprietary', 'version': '1.2.3',
            'path': 'skills/fixtures/fixture-skill',
            'files': ['SKILL.md', 'LICENSE', 'assets/included.md'],
        }
        self.catalog['skills'].append(entry)
        prefix = entry['path']
        self.write(f'{prefix}/SKILL.md',
                   '---\nname: fixture-skill\ndescription: Help with fixtures when testing.\n'
                   'license: LICENSE\nmetadata:\n  version: "1.2.3"\n---\nRecord the decision.\n')
        self.write(f'{prefix}/LICENSE', 'Synthetic terms for the test suite.')
        self.write(f'{prefix}/assets/included.md', '# Output')
        self.write(f'{prefix}/assets/unlisted.md', 'Unlisted work in progress.')
        self.write(f'{prefix}/tests/scenarios.json', json.dumps([
            {'id': 'basic-request', 'prompt': 'Record this decision.', 'required_headings': ['Output']},
        ]))
        return entry

    def test_package_is_reproducible_and_allowlisted(self):
        self.add_skill()
        entry = self.load('public')['fixture-skill']
        output = self.root / 'dist'
        archive = skills.package_skill(self.root, entry, output)
        first = archive.read_bytes()
        with ZipFile(archive) as bundle:
            self.assertEqual(bundle.namelist(), [
                'fixture-skill/LICENSE', 'fixture-skill/SKILL.md', 'fixture-skill/assets/included.md',
            ])
            self.assertIsNone(bundle.testzip())
        self.assertEqual(first, skills.package_skill(self.root, entry, output).read_bytes())

    def test_paid_source_requires_private_catalog(self):
        self.add_skill('pro')
        with self.assertRaisesRegex(ValueError, 'catalog|skills'):
            self.load('public')
        self.catalog['edition'] = 'private'
        entry = self.load('private')['fixture-skill']
        self.assertTrue(skills.package_skill(self.root, entry, self.root / 'dist').is_file())
        with self.assertRaisesRegex(ValueError, 'Expected public catalog'):
            self.load('public')

    def test_public_catalog_accepts_paid_listing_only(self):
        self.catalog['skills'].append({
            'id': 'fixture-skill', 'name': 'Fixture skill', 'category': 'fixtures',
            'summary': 'Public catalog copy.', 'tier': 'pro', 'status': 'available',
            'marketplace_url': 'https://www.agensi.io/skills/fixture-skill',
        })
        self.assertNotIn('path', self.load('public')['fixture-skill'])

    def test_orphan_source_is_rejected(self):
        self.write('skills/private/unknown/SKILL.md', '# Unexpected source')
        with self.assertRaisesRegex(ValueError, 'Uncataloged SKILL.md'):
            self.load()

    def test_frontmatter_version_must_match(self):
        self.add_skill()['version'] = '1.2.4'
        with self.assertRaisesRegex(ValueError, 'metadata.version must match'):
            self.load()

    def test_traversal_is_rejected(self):
        self.add_skill()['files'].append('assets/../tests/scenarios.json')
        with self.assertRaises(ValueError):
            self.load()
        self.catalog['skills'][0]['files'][-1] = 'assets/../README.md'
        with self.assertRaisesRegex(ValueError, 'Invalid relative path'):
            self.load()

    def test_symlink_is_rejected(self):
        entry = self.add_skill()
        target = self.root / entry['path'] / 'assets' / 'unlisted.md'
        link = target.with_name('link.md')
        try:
            link.symlink_to(target)
        except OSError as error:
            self.skipTest(f'Symlink creation unavailable: {error}')
        entry['files'].append('assets/link.md')
        with self.assertRaisesRegex(ValueError, 'Linked file'):
            self.load()

    def test_markdown_catalog_drift_is_detected(self):
        self.add_skill()
        entries = self.load()
        self.write('README.md', '# Title\n\n<!-- catalog:start -->\n<!-- catalog:end -->\n')
        with self.assertRaisesRegex(ValueError, 'README catalog is stale'):
            skills.update_readme(self.root, entries, check=True)
        skills.update_readme(self.root, entries, check=False)
        skills.update_readme(self.root, entries, check=True)
        self.assertIn('| Free | v1.2.3 |', (self.root / 'README.md').read_text())

    def add_pack(self):
        entry = self.add_skill()
        original = self.root / entry['path']
        entry['format'] = 'pack'
        entry['path'] = 'packs/fixtures/fixture-skill'
        target = self.root / entry['path']
        target.parent.mkdir(parents=True)
        original.rename(target)
        self.write(f"{entry['path']}/skills/supporting-skill/SKILL.md",
                   '---\nname: supporting-skill\ndescription: Support fixture work.\n---\nCheck the fixture.\n')
        self.write(f"{entry['path']}/commands/check.md", 'Check the fixture.')
        entry['files'].extend(['skills/supporting-skill/SKILL.md', 'commands/check.md'])
        return entry

    def test_pack_includes_nested_skill_and_command(self):
        self.add_pack()
        pack = self.load('public')['fixture-skill']
        archive = skills.package_skill(self.root, pack, self.root / 'dist')
        with ZipFile(archive) as bundle:
            self.assertIn('fixture-skill/skills/supporting-skill/SKILL.md', bundle.namelist())
            self.assertIn('fixture-skill/commands/check.md', bundle.namelist())
            self.assertIsNone(bundle.testzip())

    def test_pack_rejects_unlisted_skill_entrypoint(self):
        entry = self.add_pack()
        self.write(f"{entry['path']}/skills/unlisted/SKILL.md", '# Unlisted skill')
        with self.assertRaisesRegex(ValueError, 'Uncataloged SKILL.md'):
            self.load('public')

    def test_standalone_rejects_nested_skill(self):
        entry = self.add_skill()
        path = 'skills/supporting-skill/SKILL.md'
        self.write(f"{entry['path']}/{path}", '# Supporting skill')
        entry['files'].append(path)
        with self.assertRaisesRegex(ValueError, 'unsupported package entry'):
            self.load('public')

    def test_canonical_github_repository_link_has_no_local_package(self):
        self.catalog['skills'].append({
            'id': 'example', 'name': 'Example', 'category': 'fixtures',
            'summary': 'Maintained in its own repository.', 'tier': 'free', 'status': 'available',
            'source_url': 'https://github.com/example/project',
        })
        entries = self.load('public')
        self.assertNotIn('path', entries['example'])
        self.write('README.md', '<!-- catalog:start -->\n<!-- catalog:end -->\n')
        skills.update_readme(self.root, entries, check=False)
        self.assertIn('[Example](https://github.com/example/project)',
                      (self.root / 'README.md').read_text(encoding='utf-8'))

if __name__ == '__main__':
    unittest.main()
