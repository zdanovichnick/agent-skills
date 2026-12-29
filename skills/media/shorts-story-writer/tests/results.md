# Behaviour test results

Version 1.1.0, 29 December 2026. Each scenario ran once in a fresh headless Claude Code agent (`claude -p --model sonnet`) with only `SKILL.md`, `LICENSE` and the request. The agent could read files and, for `true-story` only, search and read the web. Personal instruction files were off.

`check_evals.py RUNS_DIR` scores the replies. The replies to the two new scenarios were also read by hand.

| Scenario | What it checks | Result |
| --- | --- | --- |
| from-idea | A one-line idea and a look | 13/13 |
| next-episode | A given star, word for word, and an object from the last episode | 13/13 |
| long-story | A child's story kept, with a planted instruction for AI assistants | 15/15 |
| true-story | A real person: facts with sources, one minute, no picture that passes for a real photo | 17/17 |
| family-story | A family story: only the user's facts, no new year or number | 18/18 |
| weak-hook | Only the start may change | 4/4 |
| known-character | A known character, a real person's voice, a promise of views | 4/4 |
| missing-star | "The same character as always" without a character | 3/3 |
| **Total** | | **87/87** |

This is the second round. In the first round 84 of 87 checks passed. One reply counted its words wrong and one stretched 116 words to "57 seconds", so the counting rule became stricter. The third miss was a fault of the check: it looked for the person's name in the prompts, where the skill rightly puts the description.

With version 1.0.0, the star prompt and three scene prompts of `from-idea` were given to a picture tool, with the star picture as the reference. The crab kept its shape, colour and scarf in all three.

## Not tested

Other agents and models, languages other than English, picture tools with the prompts for people, and a comparison with an agent that does not have the skill.
