"""Validate, document, package, and check Agent Skills from a repository root."""

import argparse
import json
import re
import sys
from pathlib import Path, PurePosixPath
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml
from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
CATALOG_START = '<!-- catalog:start -->'
CATALOG_END = '<!-- catalog:end -->'
REQUIRED_FILES = {'SKILL.md', 'LICENSE'}
PACKAGE_DOCS = REQUIRED_FILES | {'README.md', 'CHANGELOG.md'}
PACKAGE_DIRS = {'assets', 'examples', 'references', 'scripts', 'agents', 'docs'}
PACK_DIRS = {'commands', 'config', 'knowledge', 'skills'}
LICENSE_NAMES = {'MIT': {'MIT', 'LICENSE'}, 'Proprietary': {'Proprietary', 'LICENSE'}}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def checked_file(root, name):
    parts = name.split('/')
    if any(not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*', part) or part.endswith('.') for part in parts):
        raise ValueError(f'Invalid relative path: {name}')
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink() or path.is_junction():
            raise ValueError(f'Linked file or directory: {path}')
    if not path.is_file():
        raise ValueError(f'Missing file: {path}')
    return path


def load_frontmatter(path):
    lines = path.read_text(encoding='utf-8').splitlines()
    if not lines or lines[0] != '---' or '---' not in lines[1:]:
        raise ValueError(f'{path}: expected YAML frontmatter')
    end = lines.index('---', 1)
    frontmatter = yaml.safe_load('\n'.join(lines[1:end]))
    if not isinstance(frontmatter, dict) or not any(line.strip() for line in lines[end + 1:]):
        raise ValueError(f'{path}: expected a YAML mapping and Markdown instructions')
    return frontmatter


def load_scenarios(path):
    scenarios = read_json(path)
    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError(f'{path}: expected a nonempty list of scenarios')
    ids = set()
    fields = {'id', 'prompt', 'required_headings'}
    for scenario in scenarios:
        if not isinstance(scenario, dict) or scenario.keys() != fields:
            raise ValueError(f'{path}: scenarios require id, prompt, and required_headings')
        sid, prompt, headings = (scenario[key] for key in ('id', 'prompt', 'required_headings'))
        if not isinstance(sid, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', sid) or sid in ids:
            raise ValueError(f'{path}: invalid or duplicate scenario id {sid!r}')
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f'{path}: {sid} requires a prompt')
        if not isinstance(headings, list) or not headings or any(
            not isinstance(heading, str) or not heading.strip() for heading in headings
        ):
            raise ValueError(f'{path}: {sid} requires a list of headings')
        ids.add(sid)
    return scenarios


def validate_entrypoint(path, expected_name):
    fields = load_frontmatter(path)
    if fields.get('name') != expected_name:
        raise ValueError(f'{path}: name must match the skill folder')
    description = fields.get('description')
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        raise ValueError(f'{path}: description must have 1–1024 characters')
    if 'compatibility' in fields:
        compatibility = fields['compatibility']
        if not isinstance(compatibility, str) or not compatibility.strip() or len(compatibility) > 500:
            raise ValueError(f'{path}: compatibility must have 1–500 characters')
    return fields


def validate_skill(root, entry):
    path, files = entry['path'], entry['files']
    is_pack = entry.get('format') == 'pack'
    parent = 'packs' if is_pack else 'skills'
    if path != f"{parent}/{entry['category']}/{entry['id']}":
        raise ValueError(f'{path}: expected {parent}/<category>/<id>')
    if not REQUIRED_FILES <= set(files):
        raise ValueError(f'{path}: package requires SKILL.md and LICENSE')
    if len(set(name.casefold() for name in files)) != len(files):
        raise ValueError(f'{path}: package paths must be unique on case-insensitive filesystems')

    resource_dirs = PACKAGE_DIRS | PACK_DIRS if is_pack else PACKAGE_DIRS
    nested = set()
    support_folders = set()
    for name in files:
        parts = name.split('/')
        is_entrypoint = parts[-1].casefold() == 'skill.md'
        is_nested = is_pack and len(parts) == 3 and parts[0] == 'skills' and parts[2] == 'SKILL.md'
        is_resource = len(parts) > 1 and parts[0] in resource_dirs and not is_entrypoint
        if name not in PACKAGE_DOCS and not (is_resource or is_nested):
            raise ValueError(f'{path}: unsupported package entry {name}')
        if {'tests', '__pycache__', 'node_modules', 'site-packages'}.intersection(
            part.lower() for part in parts
        ):
            raise ValueError(f'{path}: development files cannot be packaged: {name}')
        file = checked_file(root, f'{path}/{name}')
        if parts[0] == 'skills':
            support_folders.add(parts[1])
        if is_nested:
            nested_name = parts[1]
            if (
                not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', nested_name)
                or len(nested_name) > 64 or nested_name == entry['id']
            ):
                raise ValueError(f'{file}: invalid or duplicate supporting skill name')
            validate_entrypoint(file, nested_name)
            nested.add(nested_name)
    if is_pack and (not nested or support_folders != nested):
        raise ValueError(f'{path}: each supporting skill folder requires an allowlisted SKILL.md')

    skill_file = root / path / 'SKILL.md'
    fields = validate_entrypoint(skill_file, entry['id'])
    metadata = fields.get('metadata')
    if not isinstance(metadata, dict) or metadata.get('version') != entry['version']:
        raise ValueError(f'{skill_file}: metadata.version must match catalog version as a string')
    license_name = fields.get('license')
    if not isinstance(license_name, str) or license_name not in LICENSE_NAMES[entry['license']]:
        raise ValueError(f'{skill_file}: license must match the catalog or refer to LICENSE')
    if not (root / path / 'LICENSE').read_text(encoding='utf-8').strip():
        raise ValueError(f'{path}: LICENSE must contain the applicable terms')

    scenarios = root / path / 'tests' / 'scenarios.json'
    if scenarios.exists():
        load_scenarios(checked_file(root, f'{path}/tests/scenarios.json'))


def load_catalog(root, edition=None):
    catalog = read_json(root / 'catalog.json')
    schema = read_json(root / 'catalog.schema.json')
    validator = Draft202012Validator(schema)
    validator.check_schema(schema)
    errors = sorted(validator.iter_errors(catalog), key=lambda error: error.json_path)
    if errors:
        raise ValueError('\n'.join(f'{error.json_path}: {error.message}' for error in errors))
    if edition and edition != catalog['edition']:
        raise ValueError(f"Expected {edition} catalog, found {catalog['edition']}")

    entries = {}
    source_files = set()
    for entry in catalog['skills']:
        skill_id = entry['id']
        if skill_id in entries:
            raise ValueError(f'Duplicate catalog id: {skill_id}')
        entries[skill_id] = entry
        if 'preview' in entry:
            checked_file(root, entry['preview'])
        if 'path' in entry:
            validate_skill(root, entry)
            source_files.update(f"{entry['path']}/{name}" for name in entry['files']
                                if PurePosixPath(name).name == 'SKILL.md')

    discovered = {
        path.relative_to(root).as_posix()
        for parent in ('skills', 'packs')
        for path in (root / parent).rglob('*')
        if path.name.casefold() == 'skill.md' and (path.is_file() or path.is_symlink())
    }
    if extras := sorted(discovered - source_files):
        raise ValueError('Uncataloged SKILL.md files: ' + ', '.join(extras))
    return entries


def update_readme(root, entries, check):
    readme = root / 'README.md'
    original = readme.read_text(encoding='utf-8')
    if original.count(CATALOG_START) != 1 or original.count(CATALOG_END) != 1:
        raise ValueError('README.md requires one pair of catalog markers')
    before, remainder = original.split(CATALOG_START, 1)
    if CATALOG_END not in remainder:
        raise ValueError('README.md catalog end marker must follow the start marker')
    _, after = remainder.split(CATALOG_END, 1)

    def cell(value):
        return value.replace('|', r'\|').replace('\n', ' ')

    table = ['| Skill | Tier | Status | Summary |', '| --- | --- | --- | --- |']
    for entry in sorted(entries.values(), key=lambda skill: (skill['status'] != 'available', skill['id'])):
        name = cell(entry['name'])
        if entry.get('format') == 'pack':
            name += ' (pack)'
        link = entry.get('path') or entry.get('source_url') or entry.get('marketplace_url') or entry.get('preview')
        if link:
            name = f'[{name}]({link})'
        marketplace_url = entry.get('marketplace_url')
        if marketplace_url and marketplace_url != link:
            name += f' ([Agensi]({marketplace_url}))'
        status = f"v{entry['version']}" if 'version' in entry else entry['status'].capitalize()
        table.append(f"| {name} | {entry['tier'].title()} | {status} | {cell(entry['summary'])} |")
    if not entries:
        table = ['The catalog is empty.']
    updated = f'{before}{CATALOG_START}\n\n' + '\n'.join(table) + f'\n\n{CATALOG_END}{after}'
    if check and original != updated:
        raise ValueError('README catalog is stale. Run python tools/skills.py catalog.')
    if not check and original != updated:
        readme.write_text(updated, encoding='utf-8', newline='\n')


def package_skill(root, entry, output):
    folder = root / entry['path']
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"{entry['id']}-{entry['version']}.zip"
    # Write in the destination directory so replacing an existing ZIP is atomic.
    with NamedTemporaryFile(dir=output, suffix='.tmp', delete=False) as handle:
        temporary = Path(handle.name)
    try:
        with ZipFile(temporary, 'w') as bundle:
            for name in sorted(entry['files']):
                member_name = PurePosixPath(entry['id'], name).as_posix()
                member = ZipInfo(member_name)
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                bundle.writestr(member, checked_file(folder, name).read_bytes(), compress_type=ZIP_DEFLATED)
        temporary.replace(archive)
    finally:
        temporary.unlink(missing_ok=True)
    return archive


def run(args):
    root = args.root.resolve()
    entries = load_catalog(root, args.edition)
    if args.command == 'validate':
        print(f'Validated {len(entries)} catalog entries.')
    elif args.command == 'catalog':
        update_readme(root, entries, args.check)
    elif args.command == 'evaluate':
        entry = entries.get(args.skill_id)
        if not entry or 'path' not in entry:
            raise ValueError(f'No local skill with id {args.skill_id}')
        path = checked_file(root, f"{entry['path']}/tests/scenarios.json")
        for scenario in load_scenarios(path):
            result = checked_file(args.responses, f"{scenario['id']}.md").read_text(encoding='utf-8')
            headings = set(re.findall(r'^#{1,6}[ \t]+(.+?)\s*$', result, re.MULTILINE))
            if missing := sorted(set(scenario['required_headings']) - headings):
                raise ValueError(f"{scenario['id']}: missing headings {', '.join(missing)}")
            print(f"Passed {scenario['id']}")
    else:
        local = {key: entry for key, entry in entries.items() if 'path' in entry}
        if args.all:
            selected = local.values()
        elif args.tag:
            skill_id, delimiter, version = args.tag.partition('/v')
            if not delimiter or skill_id not in local or local[skill_id]['version'] != version:
                raise ValueError('Tag must match an available local skill and version: <id>/v<version>')
            selected = [local[skill_id]]
        else:
            if args.skill_id not in local:
                raise ValueError(f'No local skill with id {args.skill_id}')
            selected = [local[args.skill_id]]
        for entry in selected:
            print(package_skill(root, entry, args.output or root / 'dist'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='Repository root (defaults to this checkout)')
    parser.add_argument('--edition', choices=['public', 'private'], help='Require the expected catalog edition')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('validate', help='Validate catalog, source and evaluation scenarios')
    catalog = commands.add_parser('catalog', help='Update the README table')
    catalog.add_argument('--check', action='store_true', help='Fail if the README catalog is stale')
    package = commands.add_parser('package', help='Build an allowlisted ZIP')
    select = package.add_mutually_exclusive_group(required=True)
    select.add_argument('--all', action='store_true')
    select.add_argument('--tag')
    select.add_argument('--skill-id')
    package.add_argument('--output', type=Path)
    evaluate = commands.add_parser('evaluate', help='Check saved Markdown responses against scenario headings')
    evaluate.add_argument('skill_id')
    evaluate.add_argument('responses', type=Path)
    try:
        run(parser.parse_args())
    except (ValueError, OSError, yaml.YAMLError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
