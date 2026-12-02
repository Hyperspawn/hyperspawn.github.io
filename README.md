<p align="center"><a href="https://hyperspawn.github.io/"><img src="readme/map.png" width="100%" alt="Map of every Dropbear repository"></a></p>

# hyperspawn.github.io

Every Dropbear repository on one interactive map: how they fit together and what changed.

[Dropbear](https://github.com/Hyperspawn/Dropbear) › **hyperspawn.github.io**

[![code: PolyForm Noncommercial](https://img.shields.io/badge/code-PolyForm%20Noncommercial%201.0-1f6feb)](LICENSE) [![assets: CC BY-NC-SA 4.0](https://img.shields.io/badge/assets-CC%20BY--NC--SA%204.0-8250df)](LICENSE-ASSETS)


The interactive map of every Dropbear repository: **[hyperspawn.github.io](https://hyperspawn.github.io/)**

Hover a repository to see what it uses and what it feeds. Click it for its picture, its links and what was pushed to it.
Or take one of the four walk-throughs: *Build it*, *Simulate and train it*, *The motors*, *See it and film it*. Below
the map: the three hardware versions, where the heavy files live on Hugging Face, and every commit since the public
release work began.

The same map, as a picture with a card for each repository, is in the
[Dropbear README](https://github.com/Hyperspawn/Dropbear#every-repository-on-one-map) and on the
[Hyperspawn profile](https://github.com/Hyperspawn).

## How it is built

The repositories, commits, tags, file counts and Hugging Face sizes are read live. The lines between repositories
(what feeds what) and the walk-throughs are written by hand, at the top of `src/build_page.py`, from what each
repository's README says it uses.

| File | What it does |
|---|---|
| [`src/collect_org.py`](src/collect_org.py) | Reads the org from the GitHub API (public repositories only) and the Hugging Face sizes into `src/org_state.json`. |
| [`src/prep_images.py`](src/prep_images.py) | Makes one small picture per repository from its own images. Needs the repositories cloned side by side. |
| [`src/build_page.py`](src/build_page.py) | Builds `index.html`, the pages the README pictures are rendered from, and the README block. |
| [`src/render_readme.py`](src/render_readme.py) | Renders `readme/map.png` and `readme/cards/*.png` with headless Chromium, and updates the README blocks. |
| [`src/template.html`](src/template.html) | The page itself: layout, styles, and the script for the map, the side panel and the walk-throughs. |

```bash
python src/collect_org.py
python src/prep_images.py        # only when a picture changes
python src/build_page.py
python src/render_readme.py --write ../Dropbear/README.md ../.github/profile/readme.md
```

Needs Python 3.10+, Pillow, `huggingface_hub`, the GitHub CLI and a Chromium (Playwright's
`chromium-headless-shell` works). The site has no build step of its own: `index.html` is plain HTML, CSS and
JavaScript, served by GitHub Pages.

## How it fits

Part of **Dropbear** (The robot, its versions and where to start). Hub: [Dropbear](https://github.com/Hyperspawn/Dropbear). Neighbours: [Dropbear](https://github.com/Hyperspawn/Dropbear), [.github](https://github.com/Hyperspawn/.github), [dropbear_docs](https://github.com/Hyperspawn/dropbear_docs).
The whole ecosystem: [Dropbear](https://github.com/Hyperspawn/Dropbear) (start there) · docs: [dropbear_docs](https://github.com/Hyperspawn/dropbear_docs).

## Licence

Code: [PolyForm Noncommercial 1.0.0](LICENSE). Everything else (CAD, models, docs, images, video, data, weights): [CC BY-NC-SA 4.0](LICENSE-ASSETS). Noncommercial use, sharing and remixing are welcome; commercial use needs a license from [Hyperspawn](https://hyperspawn.co) (priyanshu@hyperspawn.co). "Dropbear" and "Hyperspawn" are trademarks: see [TRADEMARKS.md](TRADEMARKS.md).

