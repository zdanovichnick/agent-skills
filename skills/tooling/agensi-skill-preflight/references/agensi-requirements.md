# Agensi delivery and packaging reference

Checked against official documentation on 2026-10-30. Recheck before submission because platform limits can change.

## Package

Source: https://www.agensi.io/docs/packaging

- ZIP containing one SKILL.md is a skill; 2–50 makes a pack. Files can be nested. A root SKILL.md counts as one of the pack's skills.
- Main SKILL.md needs YAML frontmatter and a name. Give each skill a descriptive name and description. Lowercase kebab-case names support portable local use.
- Website upload: 50 MB, 1,000 files. Agent upload: 5 MB, 100 files, text only.
- Delivery includes every SKILL.md and up to 200 other text files within 6 million characters per listing. Check delivery limits as well as upload limits.
- Executables and bundled dependency directories are unsupported. Binary assets are not served to agents.
- Script logic should stay under 20 KB; embedded data does not count toward that guidance. Each script runs independently from a temporary file, unchanged, and must not depend on other package files.

## Runtime and distribution

Sources: https://www.agensi.io/docs/how-agents-load-skills and https://www.agensi.io/docs/what-you-can-sell

Agensi loads instructions through MCP and fetches supporting files on demand. Installed plugins, hooks, slash commands and MCP settings are not distributed as functioning installations. Declare required external tools and services. Audit only user-owned or otherwise authorized source; do not export another creator's protected skill instructions.

## Review and submission

Sources: https://www.agensi.io/docs/review-and-approval and https://www.agensi.io/docs/submit-from-your-agent

Review checks structure, file types, dangerous commands, secrets, environment harvesting, network access, obfuscation and prompt injection. Static indicators require contextual review; do not claim scanner parity. New listings require human approval.

Agent submission uses creator_status, submit_skill, update_skill and related creator tools when actually connected. A preview precedes confirmation. Summary limit: 300 characters; up to 10 tags, 10 keywords and 8 use cases. Paid listings require payout setup. Never infer that a submitted listing is already live.
