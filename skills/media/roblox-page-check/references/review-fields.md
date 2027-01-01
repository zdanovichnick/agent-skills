# review.json

```json
{
 "mode": "full",
 "summary": "A new player sees a red figure in the sky and the word OBBY, but not that there are 40 levels.",
 "judged": {
  "icon_small": {"status": "fix", "why": "At 75 pixels the figure is a dot."},
  "icon_tells": {"status": "ok", "why": "Clouds and a jump: a sky obby."},
  "words": {"status": "ok", "why": "\"40 LEVELS\" can be read at half size."},
  "bottom": {"status": "fix", "why": "The word PLAY in thumbnail 2 stands in the bottom fifth."},
  "different": {"status": "fix", "why": "1 and 2 both show the same jump."},
  "ages": {"status": "ok", "why": "No blood, no weapons."},
  "says_what": {"status": "fix", "why": "The first two sentences are about codes."},
  "true": {"status": "unsure", "why": "The text names pets, but no picture shows one."}
 },
 "pictures": [
  {"file": "icon.png", "shows": "A tiny player on a cloud under a big title", "status": "fix", "why": "The title is unreadable below 150 pixels."},
  {"file": "thumbnail-1.png", "shows": "A player jumps to a cloud", "status": "ok", "why": "One clear action, large words."}
 ],
 "fixes": [
  {"where": "icon", "do": "Show only the face of the jumper, close up", "why": "At 75 pixels the whole figure is a dot."}
 ],
 "names": [
  {"text": "Cloud Jumper [WINTER SKY]", "why": "The real name comes first, the update behind it."}
 ],
 "description": "Jump from cloud to cloud in this sky obby...",
 "next_pictures": [
  {"shows": "The jumper falls between two clouds and looks scared", "words": "DON'T FALL", "reason": "Danger: no thumbnail shows it yet"}
 ],
 "from_user": ["There are 40 levels"],
 "ask": ["Does the code SKY still work?"]
}
```

| Field | Use |
| --- | --- |
| `mode` | `full`, or `text` for a name and a description only. With `text` leave out `pictures`, `next_pictures` and the first six of `judged` |
| `summary` | What a new player understands in three seconds. One or two sentences |
| `judged` | All eight answers, each with `status` (`ok`, `fix`, `unsure`) and `why`. `true` asks: do the name, the text and the pictures promise the same game? |
| `pictures` | The icon and every thumbnail, after you opened it: `file`, `shows`, `status`, `why` |
| `fixes` | At most six, the most important first. `where` is `icon`, `name`, `description`, `thumbnails`, `passes`, `badges` or `video`. Good page: `[]` |
| `names` | One to three, each with `why`. `[]` keeps the old name. The first one holds the real name, unless the user asked for another name: then add `"rename": true` |
| `description` | The full new text with line breaks as `\n`, or `"keep"` |
| `next_pictures` | Up to three ideas, each for another reason to click. `words`: at most four, or `""` |
| `from_user` | Facts that the user told you in the chat or in a file. The script accepts a number only from the page or from here. Never put your own guess here |
| `ask` | Questions and doubts for the user. They go into the report |

The report step stops when a text is too long, holds a number that nobody gave, repeats a claim such as "#1", starts with news or codes, or promises more players.
