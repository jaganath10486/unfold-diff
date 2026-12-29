# Contributing

Bug reports and small pull requests are welcome.

## Where things are

| Path | What it is |
|---|---|
| `skills/unfold/SKILL.md` | The instructions the agent follows |
| `skills/unfold/examples/` | Two finished explanations that set the tone and depth |
| `skills/unfold/scripts/unfold.py` | Lists the changed files, and checks the links in a draft |
| `demo/` | The small shop that both examples explain |
| `tests/` | Tests for the script and for the links in the examples |

## Try your change

```bash
python3 -m unittest discover -s tests     # needs only Python and Git
./demo/make.sh /tmp/tiny-shop             # a repository with two changes to explain
```

To use your copy of the skill in Claude Code, link it once:

```bash
ln -s "$PWD/skills/unfold" ~/.claude/skills/unfold
```

Then open `/tmp/tiny-shop` in Claude Code and run `/unfold HEAD~1`.

## Before you open a pull request

- Say what the skill did before your change and what it does now, on a real commit. A change to the wording of `SKILL.md` needs this most, because no test can see it.
- Keep `unfold.py` free of dependencies, and working on Python 3.9.
- When you change the demo, update both examples. The tests check their links, but not their numbers.
- Raise `version` in `.claude-plugin/plugin.json`. People who installed the plugin get the update only when that number changes.
