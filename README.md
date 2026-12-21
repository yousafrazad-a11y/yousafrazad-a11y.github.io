# Yousaf Raza

Academic CV and research pages. The source of truth is [cv.toml](cv.toml). The website, US Letter PDF and BibTeX entries are built together.

## Edit the CV on GitHub

Open `cv.toml`, select the pencil icon, edit the text between quotation marks, and commit to `main`. The **Publish academic CV** workflow builds and publishes the new version. Check the **Actions** tab for the deployment URL. Reload the website and use **Download CV** to verify the updated PDF. The generated files live in the Pages deployment.

- **Biography** — `intro` is the short web introduction. `interests` appears under Research focus in the PDF.
- **Links** — add a line under `[links]`. Each link appears on the website and in the PDF.
- **Education** — edit the date strings or add another `[[education]]` block. Leave an unused date or detail empty.
- **New paper** — copy an entire `[[papers]]` block and give it a unique lowercase id. Put the most recent paper first. This version expects an arXiv identifier. Keep authors in publication order and match your own name to the profile name for bold styling. Use `summary` for the home page, `finding` for the PDF, and `abstract` for the paper page. Set `abstract_label = "Research summary"` for a paraphrase. Use `resources = {}` when you have no extra links.
- **Accepted paper** — update `venue`, `year`, `conference` (full proceedings title), and `track`. A blank conference field produces a preprint citation.
- **Teaching, experience and awards** — copy the template at the bottom of the file. Change the section name to `[[teaching]]`, `[[experience]]`, or `[[awards]]` as appropriate. Each entry takes `title`, `organization`, `dates`, and an optional `detail`.
- **Discovery** — each paper has its own static page and citation metadata. See [optional local copies](paper-pdfs/README.md) to host a permitted PDF next to its abstract.

## Run locally

Python 3.11 or later is required. On macOS or Linux, run these commands from the folder containing this README.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
python -m http.server 8000 --directory _site
```

Open [localhost](http://localhost:8000/). To create a portable HTML file with embedded fonts and CV download, run `python build.py --standalone Yousaf_Raza_CV.html`. In that portable file the paper titles open the arXiv records. The deployed site has separate paper pages.

## Configuration

GitHub Pages uses **GitHub Actions** as its source. The included workflow listens for pushes to `main` and manual runs. Only the generated site is deployed. A public repository exposes the source as well. There are no tracking scripts, remote fonts or API keys. Lora and DM Sans are bundled with their SIL Open Font License files in `theme/fonts`.
