# Profile assets

- `press.py` renders every static asset in `assets/` and writes `README.md`: the profile as a press proof, with paper and ink, crop marks, and three printing plates (cyan, magenta, yellow) that only appear in motion. Edit the text in `press.py`, then run `pip install fonttools uharfbuzz && python scripts/press.py`. The `Monthly rebuild` workflow runs it on the first of each month.
- `stats.py` renders the activity cards from the GitHub GraphQL API. The `Profile activity` workflow runs it every day and publishes the result to the `output` branch.

Text is converted to outlines so the cards look the same on every device: Syne and Plus Jakarta Sans for the press-proof design, and Inter for the activity cards (`fonts/`, all under the SIL Open Font License). The palette in `svglib.py` and `press.py` matches keylorpineda.dev.
