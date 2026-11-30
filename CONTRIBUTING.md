# Contributing

The most useful thing you can send is **a correction backed by data**.

## Good contributions

- A solved puzzle key we are missing, or a row in `data/solved_keys.txt` that fails
  `python scripts/verify_solved_keys.py`.
- A pool's assigned-range log (this would let the race analysis in `docs/04` use a real measurement).
- A measurement that contradicts a page, with the command that produced it.
- A statistical test that should be on the list, with a planted-signal control showing it can see something.
- Typos, unclear wording, broken links.

## Please do not

- Post a private key for an **unsolved** puzzle, anywhere in this repository. If you ever find one, spend
  it to your own address the way the puzzle intends, through a private submission path.
- Open pull requests that add solver, kernel or fleet code. This repository is about results and methods.

## Pull requests

1. Keep the tag system (**MEASURED / DERIVED / CITED / CLAIMED**) honest: a number is `MEASURED` only if
   a script or log in the repo produces it.
2. Run `python -m unittest discover -s tests`. If a result changes, regenerate `results/` and say why.
3. If you change a figure's data, re-run `python scripts/make_figures.py` and commit the new SVGs.
