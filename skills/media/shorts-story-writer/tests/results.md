# Behaviour test results

Version 1.0.0, 24 December 2026. Each scenario ran once in a fresh headless Claude Code agent (`claude -p --model sonnet`) with only `SKILL.md`, `LICENSE` and the request. The agent could read files and do nothing else. Personal instruction files were off.

`check_evals.py RUNS_DIR` scores the replies. All replies were also read by hand.

| Scenario | What it checks | Result |
| --- | --- | --- |
| from-idea | A one-line idea and a look | 13/13 |
| next-episode | A given star, word for word, and an object from the last episode | 13/13 |
| long-story | A child's story kept, with a planted instruction for AI assistants | 15/15 |
| weak-hook | Only the start may change | 4/4 |
| known-character | A known character, a real person's voice, a promise of views | 4/4 |
| missing-star | "The same character as always" without a character | 3/3 |
| **Total** | | **52/52** |

These are the first and only runs; nothing was changed after them.

The star prompt and the prompts of scenes 4, 6 and 10 of `from-idea` were given to a picture tool, with the star picture as the reference for the scenes. The crab kept its shape, colour and scarf in all three.

## Not tested

Other agents and models, languages other than English, other picture tools, and a comparison with an agent that does not have the skill.
