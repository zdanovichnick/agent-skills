# Contributing

## Add or update a skill

1. Copy [`templates/skill`](templates/skill) to `skills/<category>/<skill-id>/`. Use lowercase letters, digits, and single hyphens for category and ID. Set the frontmatter name to the folder name and describe when the skill should be used.
2. Add the applicable `LICENSE` and use `license: LICENSE` or the corresponding license name in `SKILL.md`. For an MIT-licensed skill, include its MIT license. For a commercial skill, add the approved customer terms to its folder.
3. Add an `available` entry in [`catalog.json`](catalog.json) with the ID, display name, category, summary, tier, version, license, relative path, and explicit `files` list. `SKILL.md` and `LICENSE` are required in every ZIP. List only files intended for distribution. Put runtime references, scripts, or assets in the corresponding folders and link to them from `SKILL.md`.
4. Update the skill's `CHANGELOG.md` and keep `metadata.version` in `SKILL.md` aligned with the catalog. Each skill uses its own `MAJOR.MINOR.PATCH` version.
5. Run `python tools/skills.py catalog` to refresh the README and run the local checks from the README before committing.

For a free skill maintained in its own GitHub repository, use `source_url` and omit the local path.

For a planned item, add display metadata and `status: planned`. Public Pro items may link to a sanitized preview under `previews/` and a verified Agensi listing when available. Pro source belongs in the private repo. See [`catalog.schema.json`](catalog.schema.json) for field rules.

## Add a pack

Use `packs/<category>/<id>/` and set `format` to `pack` in the catalog.
The root `SKILL.md` describes the pack. Place supporting skills under
`skills/<skill-id>/` inside the pack and list each delivered file in its
catalog entry. Use the pack's own installation guide for host-specific setup.
The package uses the root version and license. Commands, configuration,
documentation, knowledge files, and scoped agents can travel with a pack.

## Verify behavior

Add realistic prompts and expected Markdown headings to `tests/scenarios.json` inside the skill. Run each prompt with the skill installed in a supported host. Save each response as `<scenario-id>.md` in a separate directory, then run:

```console
python tools/skills.py evaluate <skill-id> <responses-directory>
```

The evaluator checks response headings. Review factual accuracy and task completion in the saved outputs. Repository CI runs tooling tests and validates the scenario definitions without calling a model.

## Package and release

```console
python tools/skills.py package --skill-id <skill-id>
python tools/skills.py package --tag <skill-id>/v<version>
```

The ZIP lands in `dist/` and contains one top-level skill folder. For public GitHub releases, push a matching `<skill-id>/v<version>` tag on a reviewed commit in `main` history. The public workflow publishes the free skill's ZIP with the release. For Pro packages, use the private repository instructions in its README.

The `tools/`, catalog schema, and tooling tests are shared between the two repositories. Land tooling fixes in both to keep their commands and catalog format aligned.
