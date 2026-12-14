# Evidence and scoring

Score a named task on a named screen. Record route alias, viewport, role, locale, theme, state and source of evidence. A production URL allows passive inspection only when authorized. Do not submit forms or follow private links to collect evidence. Never upload the material elsewhere.

| Code | Check 1 | Check 2 | Check 3 |
| --- | --- | --- | --- |
| H Hierarchy | Screen purpose apparent | Primary action distinct | Essential facts precede the decision |
| T Typography | Body copy readable | Headings distinguish levels | No cut or overlapping glyphs in visible text |
| C Color | Measured text contrast meets target | Meaning survives without hue | Accent roles are predictable |
| S Spacing | Main alignment edges agree | Related items grouped | Containers hold children without crowding or escape |
| M Mobile | Narrow view fits the document | Entire primary control and options visible at narrow width | Usable at enlarged text with no task loss |
| A Accessibility | Persistent visible labels or clear control text | Programmatic names and relationships verified | Keyboard order, focus visibility and activation verified |
| N Navigation | Next step clearly named | Destination or result verified | Error, empty or back recovery verified |
| D Consistency | Equivalent controls have equivalent styling | Recurring type roles match | Distinctive choices convey the product or task beyond interchangeable template styling |

Use P for observed pass, F for a demonstrated shortfall and ? for unavailable or inapplicable evidence. Give every decision an observation or reference, including passes. One row may mix methods. Keep a principal cause together in the roadmap even when it affects multiple outcomes. Do not fail unrelated checks for the same fault. If sources disagree, state both, prefer a reproducible current observation for that exact state, and use ? when unresolved. A clean check is a result.

Compute each row and the total as 100 × P / (P + F), rounded to the nearest integer with halves rounded up. Count checks directly, never average rounded row scores. All checks have equal weight. Report tested count out of 24 and unknown IDs. A row with zero evidence is unscored. Withhold the overall number below 12 observed checks or fewer than four represented rows. Otherwise label any incomplete result provisional. Show counts even when withholding a number. An access or payment blocker always outranks the total. Never extrapolate a screen score to the whole product. Scores describe observed usability and design judgments, never likelihood of AI authorship. Avoid comparisons across coverage sets.

## What you can establish

- A screenshot supports visible grouping, cut edges, labels and reading order. A clipped frame may result from a crop. Confirm that it represents the viewport before assigning M1. Do not infer exact CSS, responsive behavior at other sizes, accessible names, focus, handlers, network or contrast from appearance. If image access is missing, ask for a redacted description.
- Source can establish structural facts such as an unlabeled control, hard size constraints or a conflicting token. Trace applicable rules and cascade. Describe computed predictions separately from runtime observations. If two tracks are 180px with an 18px gap, their minimum is 378px before padding. A 320px content box cannot contain them.
- A runnable preview allows checking representative widths near 320, 390, 768 and 1440 CSS px. Inspect intentional local scrolling separately. Preserve wide comparison tables in a labeled focusable region if navigation works. Only grade M3 after enlargement. Use the project's contrast tools on resolved foreground and background colors, including state changes. Target 4.5:1 normal text, 3:1 large text and essential control boundaries. Record the pair and context. These are checks, not certification.
- For interaction evidence use existing authorized test observations, recordings or non-mutating navigation. Distinguish a visible control from a verified outcome. Name the smallest safe follow-up to resolve each high-impact unknown.

## Template signals

Test the hypothesis by removing a decoration mentally. Does it explain a grouping, show status, illustrate the actual product or express the approved brand? Keep it if it does. Otherwise name its cost. Examine equal-weight repeated cards hiding a queue, generic hero copy above the actual offer, gradient buttons competing for attention, pillars of identical feature icons, giant empty areas that bury pricing, and arbitrary radii across sibling controls. One gradient or rounded corner alone is not a finding. An established utilitarian interface can earn D3 by making domain tasks clear.
