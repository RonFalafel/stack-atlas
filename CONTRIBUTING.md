# Contributing

Thank you for helping. Small pull requests are the easiest to review; for something big, open an issue first.

## Where things are

| Folder | What |
|---|---|
| `skills/stack-atlas/` | What gets installed: `SKILL.md`, the scripts, the page and its references |
| `tests/` | Unit tests, browser checks, and the made-up marketplace that they use |
| `docs/` | The three example atlases, the pictures of the README, and the demo site |

## Run the tests

```bash
python3 -m unittest discover -s tests                                             # a few seconds
uv run --with playwright python tests/browser_test.py                             # in Chrome, about half a minute
uv run --with playwright python tests/browser_test.py --browser firefox           # or webkit
uv run --with playwright python tests/browser_test.py docs/sock-shop              # on another atlas
```

The first run in Firefox or WebKit needs `uv run --with playwright playwright install firefox webkit`.

## Rules of the house

- The scripts use only the standard library and run on Python 3.9.
- The page is one file. It loads nothing from the network.
- A change of the page comes with a check in `tests/browser_test.py` that fails without it.
- When the look changes, take the pictures again: `uv run --with playwright --with pillow python docs/pictures.py`.
- Texts are in plain English: short sentences, no jargon.
- No real systems in tests or examples, unless their code is public.
