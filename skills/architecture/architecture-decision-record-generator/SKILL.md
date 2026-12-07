---
name: architecture-decision-record-generator
description: Draft or revise a Markdown architecture decision record (ADR) when a team needs to document a technical decision, compare alternatives, or record trade-offs and follow-up work.
license: MIT
metadata:
  version: "0.1.0"
---

# Architecture Decision Record Generator

1. Identify the decision, its status, and the constraints that matter. If the choice is still open, mark the ADR Proposed and capture the missing information under Open questions.
2. Summarize the alternatives the user considered and compare them against the stated constraints. Record any suggestions as options for review.
3. State the chosen option and rationale. If the choice is pending, record that status in the Decision section.
4. Capture consequences, including benefits, downsides, and follow-up work. Attribute evidence to material supplied by the user or found in the project. Mark unknown owners, dates, and measurements as open questions.
5. Use [the ADR template](assets/adr-template.md). Return the draft in Markdown unless the user asks you to write a file. When editing an existing ADR, preserve its ID and any confirmed links.
