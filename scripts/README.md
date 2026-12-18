# Profile assets

- `press.py` renders every asset in `assets/` and writes `README.md`: the profile as a press proof, with paper and ink, crop marks, and three printing plates (cyan, magenta, yellow) that only appear in motion. Edit the text in `press.py`, then run `pip install fonttools uharfbuzz && python scripts/press.py`. The `Monthly rebuild` workflow runs it on the first of each month.
- `stats.py` renders activity cards from the GitHub GraphQL API. The README no longer shows them, since GitHub draws its own contribution calendar right below it; the script stays for reuse.

Every card comes in four files: a wide sheet (1000 units) and a phone sheet (540 units), each in light and dark. The README picks one with `<picture>`: the phone sheet below 1012 px of viewport, so text stays readable at 375 px.

Motion rules: only the hero moves, once. The plates converge under the name and a lens passes over it, then the card stays still. Nothing that carries text is ever animated or starts hidden, so any frame, including the first, reads in full; the plates and the lens are hidden by attribute when not animating. `prefers-reduced-motion` turns all of it off.

Text is converted to outlines so the cards look the same on every device: Syne and Plus Jakarta Sans for the press-proof design, and Inter for the activity cards (`fonts/`, all under the SIL Open Font License). The palette in `svglib.py` and `press.py` matches keylorpineda.dev.
