# Fields of quiz.json

A complete example with three questions:

```json
{
 "title": "Ocean quiz: 3 questions",
 "topic": "OCEAN QUIZ",
 "hook": "Can you get 3 out of 3?",
 "format": "vertical",
 "theme": "ocean",
 "seconds": 5,
 "music": "bounce",
 "questions": [
  {
   "ask": "How many hearts does an octopus have?",
   "options": ["One", "Two", "Three", "Nine"],
   "answer": "Three",
   "fact": "One pumps blood around the body, two serve the gills.",
   "level": "EASY",
   "proof": {"url": "https://en.wikipedia.org/wiki/Octopus", "quote": "They have three hearts"}
  },
  {
   "ask": "True or false: this shell was found on our beach.",
   "options": ["True", "False"],
   "answer": "True",
   "picture": {"file": "pictures/shell.jpg", "credit": "own picture"},
   "proof": {"why": "The user found it"}
  },
  {
   "ask": "Which ocean is the largest?",
   "answer": "The Pacific Ocean",
   "level": "FINAL",
   "proof": {"url": "https://en.wikipedia.org/wiki/Pacific_Ocean", "quote": "The Pacific Ocean is the largest and deepest"}
  }
 ],
 "end": {
  "ask": "How many did you get?",
  "levels": [{"from": 0, "to": 1, "name": "Beach visitor"}, {"from": 2, "to": 3, "name": "Captain"}]
 },
 "post": {"title": "Ocean quiz: can you get 3 out of 3?", "text": "Write your score in the comments.", "hashtags": ["#quiz", "#trivia", "#ocean"]}
}
```

## The whole quiz

| Field | Meaning |
| --- | --- |
| `title` | Name of the quiz, at most 100 characters |
| `topic` | Small label on every screen, at most 28 characters |
| `hook` | Large text of the first screen and the cover, at most 70 characters. Five to eight short words look best |
| `hook_source` | Only when a text says how many people know or fail this: the study that counted them |
| `format` | `vertical` 1080x1920 (default), `square` 1080x1080, `wide` 1920x1080 |
| `theme` | `night` (default), `ocean`, `sunny`, `candy`, `forest` |
| `accent` | Another light colour for the clock and the labels, such as `"#ffcc33"`. Can be left out |
| `seconds` | Time to think, a whole number from 3 to 15, default 5 |
| `music` | `bounce` (default, happy), `tense`, or `none`. The clock and the bells are always there |
| `questions` | 3 to 12. Five make a video of about one minute |
| `end` | `ask` (at most 60 characters) and, if you like, 2 to 4 `levels` that together cover every score from 0 to the number of questions |
| `post` | `title` (at most 100), `text` (at most 600) and 1 to 5 `hashtags`. When the quiz is not in English, also `labels` for the post text, such as `{"sources": "Fuentes", "pictures": "Fotos"}` |

All texts are shown as you write them, so write them in the language of the quiz. Emoji and scripts such as Arabic, Hebrew, Hindi and Thai cannot be drawn.

## One question

| Field | Meaning |
| --- | --- |
| `ask` | The question, at most 110 characters. Under 60 is easier to read |
| `options` | 2 to 4 choices, at most 45 characters each. Leave the field out for a question without choices: the viewer thinks, then the answer appears |
| `answer` | Exactly the same text as the right choice |
| `fact` | One short sentence that appears with the answer, at most 100 characters. Can be left out |
| `level` | A small label, such as `EASY`. Can be left out |
| `picture` | `file` inside the quiz folder, and `credit`. The whole picture is shown, nothing is cut |
| `proof` | `url` and `quote`: at least three words, copied from that page. Add `file` only when the script cannot open the page. Or `why`: when only the user can know it, or for a calculation, written out |

## Voice files

Put them in `voice/` inside the quiz folder: `hook`, `q1`, `a1`, `q2`, `a2` and so on, and `end`, as mp3, wav, m4a, ogg or flac. You can leave out any of them. `q1` is question 1 with its choices; the clock starts when it is over. `a1` is the answer. The music gets quieter below the voice.

## Files that the program writes

`proof.json` (what was found on which day), `quiz.mp4`, `cover.jpg`, `post.txt` (title, text, hashtags, sources, picture credits), `review.jpg` (every question before and after the reveal), and `draft.mp4` for a draft.
