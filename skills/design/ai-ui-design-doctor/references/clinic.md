# From evidence to a small fix

## Worked screenshot

A full mobile viewport shows a coffee checkout. The title, product, order amount and single Review order button establish the task. Headings and details are readable, with no clipped text. The selected rate has a radio indicator and consistent accents. Contrast is unmeasured. The sections align and related items are grouped, but the Express option border runs past the right edge. The email input has only placeholder text in the frame. There is no interaction recording. Repeated floating panels and a gradient compete with the delivery decision, while peer controls and type roles match.

Run the [optional calculator](../scripts/score.py) unchanged with Python 3.10+ or calculate by hand. Quote each argument, especially question marks.

```text
python score.py "PPP" "PPP" "?PP" "PPF" "FF?" "F??" "P??" "PPF"
```

13 passes, five failures, six unknowns. 13/18 rounds to **72/100 provisional**. To interpret it, point out that two mobile failures outweigh the good typography for a shopper in a hurry. Unknowns are C1, M3, A2, A3, N2 and N3. Exit 2 means malformed input. The helper does not inspect a site.

**P1 first.** The right option extends beyond the frame. Check the grid's minimum tracks and its parent's available width. An illustrative fix follows. Verify all option borders and values fit at 320 and 390 without hiding overflow.

```css
.rates {
  display: grid;
  gap: .75rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
}
.rates > label { min-inline-size: 0; overflow-wrap: anywhere; }
```

**P1 quick win.** Keep the existing email binding and constraints. Add a visible label using the real input ID. Confirm the name remains visible after typing and inspect the accessibility tree.

```html
<label for="email">Email address</label>
<input id="email" type="email" name="email" autocomplete="email" required>
```

**P2 later.** Reduce panel framing around order details before changing brand color. Keep fees, cart identity and total. Test keyboard order and validation with a safe fixture. No checkout behavior was verified from this image.

## Other tasks

- Dashboard. A threshold alarm has the same color and size as decorative KPIs. Show the affected queue first, pair status with text, and leave sortable headers intact. Retest the longest status and a zero-row filter.
- Landing page. Three equally strong actions delay the decision. Retain existing hrefs and use the existing secondary link style for docs and login. Test the primary link with a keyboard.
- Existing system. Compare a problem element with a neighboring approved component. Replace only the accidental override. Example for a project that already defines this role, `.settings-label { color: var(--text-secondary); }`. Check each theme first.
- Dense data. A scrollable table is purposeful when it preserves comparison and can be operated with a keyboard. Avoid converting it to cards reflexively.

Prompts to try include “Which part of this Vue template hides the next step?” and “Audit this public signup page. Separate visible defects from checks that require a test account.”
