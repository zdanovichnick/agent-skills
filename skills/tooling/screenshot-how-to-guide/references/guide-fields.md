# guide.json

```json
{
  "title": "Invite a teammate to Harbor Desk",
  "intro": "Give a colleague their own login.",
  "before": ["You need the **Owner** role."],
  "cover": {
    "1": [[1166, 15, 1398, 43]],
    "2": [{"box": [510, 304, 740, 328], "text": "name@example.com"}]
  },
  "steps": [
    {
      "title": "Start the invite",
      "do": "Click **Invite member** at the top right.",
      "shot": 1,
      "marks": [[1267, 88, 1394, 127]],
      "result": "A window opens."
    },
    {
      "title": "Send the invite",
      "do": "Type the work e-mail address {a}. Then click **Send invite** {b}.",
      "shot": 2,
      "marks": [[498, 294, 942, 338], [837, 445, 942, 484]],
      "crop": [440, 160, 1000, 540],
      "warning": "The invite goes out at once."
    }
  ],
  "after": "Your colleague gets an e-mail."
}
```

A box is always `[left, top, right, bottom]` in pixels of the real screenshot: the red numbers on the ruler.

## The guide

| Field | Meaning |
| --- | --- |
| `title` | Needed. What the reader can do afterwards, starting with a verb |
| `intro` | One or two sentences: what for, for whom |
| `before` | A list of things the reader must have first. Only what the user said or a screenshot shows |
| `steps` | Needed. The list of steps in order |
| `after` | What happens next, or how the reader knows that it worked |
| `cover` | For each shot number, the parts to hide in every picture made from that shot. A box alone gives a dark bar. `{"box": ..., "text": "name@example.com"}` writes a made-up text in the colors of the screen: use it for a field that the step is about |
| `public` | A list of e-mail addresses or numbers that may stay in the text, such as a support address. Without it, the check refuses them |
| `lang` | The language of the guide, such as `"uk"` or `"de"`. Default `"en"` |
| `labels` | Needed when `lang` is not English. Your translation of all of these: `before` (Before you start), `result` (You should see), `tip` (Tip), `warning` (Careful), `gap` (To fill in), `after` (When you are done), `step` (Step), `steps` (Steps), `picture` (Screenshot for step) |
| `paper` | `"A4"` (default) or `"Letter"` for the United States and Canada |
| `color` | The color of the marks, default `"#d6246e"`. Change it when the app itself uses that color |

## A step

| Field | Meaning |
| --- | --- |
| `title` | Needed. Two to six words, starting with a verb |
| `do` | Needed. The action. `**Bold**` for the exact names on buttons, menus and fields |
| `shot` | The number of the screenshot. Leave it out when no screenshot belongs to the step |
| `marks` | The boxes of the things to click or fill in, one box around each whole button, field or row. One is best, three at most |
| `crop` | The part of the screenshot to show. Use it for a small window on a large screen, and for every screen with an empty lower half: then two steps fit on a page of the PDF. Leave enough around it to see where it is |
| `result` | What the reader sees when it worked. Only from the next screenshot or from the user |
| `tip`, `warning` | One sentence, only when it helps. A warning is for a thing that costs money, sends something or cannot be undone |
| `gap` | What you do not know and somebody must fill in |

With one mark, the picture shows the number of the step. With more marks, the picture shows 4a, 4b, 4c, and the text must say `{a}`, `{b}`, `{c}` where each one belongs.

## Writing rules

- One action in each step. Filling in one form and pressing its button is one step.
- Start with where to look when the thing is hard to find ("At the top right, click ...").
- Short sentences. No "simply", "just" or "easily": a reader who is stuck feels worse.
- Say "click" for a computer and "tap" for a phone.
- Do not describe the picture. Say what to do.
- A last screen that only shows success is a `result`, or a step "Check that it worked" when the reader must look for something.
