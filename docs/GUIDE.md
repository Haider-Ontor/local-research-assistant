# Research Assistant - full guide

Back to the [README](../README.md).

## Download and install (Windows 10/11)
1. **[Download `ResearchAssistant-Setup.exe`](https://github.com/Haider-Ontor/local-research-assistant/releases/latest/download/ResearchAssistant-Setup.exe)** (always the newest version; also under **Releases** on
   the right of the GitHub page).
2. **Run it.** No administrator rights are needed, and nothing has to be installed first - no Python, Git or Visual
   C++. It isn't code-signed, so Windows may say "Windows protected your PC": click *More info → Run anyway*.
3. **Pick a folder** with space for AI models (1-20 GB) that OneDrive doesn't sync. The installer copies the app, then
   installs Python and its libraries **inside that folder** (about 400 MB) and downloads the AI engine that suits the
   computer's graphics card - about 5-10 minutes on a normal connection. If the internet drops, the app finishes this
   on first start (details in `install-log.txt`).
4. **The app opens in your browser** with a short setup page: choose your papers folder and press
   **Download and set up** for the AI model it suggests for your computer. Then start asking.

**Next time:** the **Research Assistant** shortcut in the Start menu (or on the desktop). **Uninstall** from Windows
Settings → Apps; your papers index and downloaded models stay in the folder (delete it to remove them too). The
installer is built from this repository's source by GitHub Actions (`.github/workflows/release.yml`,
`installer/ResearchAssistant.iss`) and includes Microsoft's Visual C++ runtime DLLs, which the AI engine needs
(redistributed under Microsoft's licence terms).

**Updates:** **⚙️ Settings → Application updates** shows your version and checks for a newer release; the sidebar
also shows **⬆️ Update available** when there is one. **Install** replaces only the app's own files (your papers
index, settings, engine and models stay), then quit and reopen.
A copy cloned with git is updated with `git pull`.

**Without the installer** (same thing, by hand):
1. **Download** the latest release: on GitHub, **Releases → Research Assistant vX → `ResearchAssistant.zip`**. (It
   includes the C++ runtime the AI engine needs; **Code → Download ZIP** doesn't, so on a PC without the Microsoft
   Visual C++ Redistributable use the release zip.)
2. **Extract** it to a folder of your choice that OneDrive doesn't sync - for example `C:\ResearchAssistant` (the AI
   models are several GB).
3. **Double-click `Start Research Assistant.bat`.** If Windows says "Windows protected your PC", click *More info →
   Run anyway* (it's a short script you can open in Notepad to read).
   - The first time, it installs Python and the app's libraries **inside that folder** (about 400 MB, 1-2 minutes;
     nothing is installed anywhere else) and puts a shortcut on your desktop.
   - Then the app opens in your browser with a **setup page**: it shows what your computer has (graphics card,
     memory), asks for your papers folder, and **suggests the AI model that suits your computer**. Press
     **Download and set up**: the AI engine (llama.cpp, the right build for your graphics card), the search model and
     the AI model download in the background (resumable, each file checked against its published checksum), then
     your papers are indexed and you can start asking.
4. **Next time:** the desktop shortcut. Everything stays in that folder; to uninstall, delete the folder and the
   shortcut.

**What it needs:** Windows 10 or 11 (64-bit) - nothing else installed beforehand - an internet connection for the
first setup, and disk space for the
model you pick (1-20 GB; about 7 GB for the suggested model on an 8 GB graphics card). A graphics chip is optional, and every common kind works: **NVIDIA** (CUDA engine), **any AMD
Radeon** - RX cards and the Radeon graphics built into Ryzen processors - and **any Intel Arc** - A- and B-series
cards and the Arc graphics built into Core Ultra processors (both with the Vulkan engine; AMD's ROCm and Intel's
SYCL engines can be installed instead in the 🧠 Models tab). Integrated graphics shares the computer's memory
(Windows lets it use up to half), so a 16 GB laptop runs models up to about 7 GB on it. With two graphics chips
(say integrated Radeon plus an NVIDIA card) the AI runs on the stronger one only. Without a usable graphics chip,
or with Intel's older UHD / Iris Xe graphics, the AI runs on the processor (slower; the app then suggests a small
model). Zotero is optional.

PDFs are read as layout-aware Markdown (pymupdf4llm): two-column pages in the right order, tables as real
tables (every value under its column), section headings kept with each passage, page numbers kept for citing.
(MarkItDown was tested too: on two-column papers it mixes the columns and loses page numbers, so it isn't used.)

## Start and stop
- **Start:** double-click **Start Research Assistant.bat** (or a Desktop shortcut to it). A small window opens, the
  AI engine loads (~10 s), any new papers are indexed, and the app opens in your browser (http://127.0.0.1:8510).
- **Stop:** press **Quit** at the bottom of the sidebar, or close the small window. It also stops by itself
  10 minutes after you close the browser tab.
- **Nothing runs in the background.** The app starts its own AI engine (llama.cpp, in the `engine` folder)
  and Windows shuts it down with the app. LM Studio is not needed (its downloaded models can be used, though).
- The app only accepts connections from this computer, not from other devices on your Wi-Fi.

## Getting more models: the 🧠 Models tab
- **This computer** - graphics card, memory, processor, and the AI engine build that suits them (cuda-13 or cuda-12 for NVIDIA; vulkan for AMD Radeon
  and Intel Arc, cards and integrated graphics, with rocm and sycl as alternatives; cpu without a graphics chip). You can install or switch the engine here.
- **Suggested for this computer** - a curated list of open models (Qwen 3.5, Gemma 4, Ministral 3, GLM-4.6V,
  Qwen3-VL, gpt-oss, Phi-4, …), each with the **best version that runs fully on your computer** (Q6_K, Q5_K_M,
  Q4_K_M, … - smaller versions need less memory and are a little less accurate). ⭐ marks the app's suggestion;
  **Download**, then **Use it**. Toggle 👁 Vision off to see text-only models too.
- **Any model from Hugging Face** - search by name, or paste a link to a model page or file. The app lists the
  versions with a rough fit, and **🔍 Work out exactly how it runs** reads the model's description (its first ~10 MB,
  not the whole file) to tell you precisely which versions fit, how much text they can read at once, whether they can
  look at figures and whether they think before answering. Gated models (e.g. Llama) need you to accept their licence
  on Hugging Face and add an access token (🔑).
- **Downloads** run in the background while you keep working, pick up where they stopped if the connection drops,
  and are checked against Hugging Face's checksums. Models go into `models\<publisher>\<model>\`.

How the suggestion is made: each model's memory use is worked out from its layout (layers, attention cache, what
stays in normal memory, the vision part) for your graphics card's memory; the versions that run fully on the card
are kept; then models are ordered by a rough quality rank for reading papers (bigger and newer first, a small
bonus for models tested with this app), plus the version's quality. Without a graphics card, smaller models are
preferred because the processor is slower. Maintainers refresh the list with `tools\update_catalog.py`.

## Choosing the AI model
Sidebar → **🧠 AI model** lists every chat model on your computer: the `.gguf` files in the app's `models` folder, in
LM Studio's model folder, and in any folder you add to `MODEL_DIRS`. For each one it shows:
- its size and quantisation, how much text it can read at once, whether it can think before answering
  (🔬 Careful mode) and whether it can look at figures (👁 - it has a vision file next to it);
- whether it **fits your GPU**: the app reads each model's layout and estimates the GPU memory it needs (within
  ~0.15 GB of measured use on the test laptop). A model that only fits without its vision part runs that part on the
  CPU; a model too big for the GPU runs partly on the CPU (it works, but answers are several times slower).

Pick one and press **Use …**: the answer engine reloads with it in 10-20 s while the app keeps running, and your
choice is remembered. If the model won't start, the app goes back to the previous one and shows why. Switch
**👁 Vision** off to free GPU memory when you don't need figure explanations. Searching your papers always uses
nomic-embed, so your index stays valid whichever model you pick.

From a terminal: `python start.py --list-models` shows the models found; `python start.py --model gemma` starts
with (and remembers) the model whose file name contains "gemma"; add `--no-vision` to leave its vision part off.
The `.bat` passes these through too.

Tested with Qwen3.5-9B (default - best answers), Qwen3-8B, Gemma-4-E4B and GLM-4.6V-Flash, all Q4_K_M on an
8 GB GPU. Any model llama.cpp can run should work; models with a chat template that supports `enable_thinking`
think in Careful mode only.

## Adding papers
- **Zotero:** add papers as usual. Metadata (title, authors, journal, DOI) comes straight from Zotero.
- **Folder:** drop PDFs into your papers folder (`PAPERS_DIR`; subfolders are fine). Details are looked up from
  the DOI printed in the PDF; if a citation looks wrong, open the paper in the Library tab and paste its DOI.
  Patents, theses and reports without a DOI get guessed details - add those to Zotero for proper citations.
- Click **Check for new papers** in the sidebar (or just restart). Only new/changed files are processed.

## How your papers are read
Every PDF is read once when it arrives (or changes): page by page into Markdown (columns in order, tables as tables,
headings and page numbers kept), split into ~220-word passages, and stored with a meaning fingerprint in
`data\index.db`. A sentence cut off at the bottom of a page is completed from the next page, and a table carried
over to the next page stays one passage; such a passage is cited with its page range (*pp. 12–13*).

A question searches **all** passages of **all** papers (by meaning and by keywords); the best passage of each paper
comes first, so an answer draws on up to about 10 different papers, and **📚 more papers in your library mention
this** under the answer lists the ones that matched but didn't fit. Two optional steps, both local
(**⚙️ Settings → How your papers are searched**):
- **Re-ranking** - a small re-ranking model (download it in Settings: *BGE Reranker v2 M3*, 418 MB, or the 35 MB
  English-only *Jina Tiny* for computers without a graphics card) reads the best matches next to your question. Each
  paper's most relevant passage is then used and put first. It adds about half a second with a graphics card and
  skips look-ups of a word or two. It never changes which papers an answer draws on.
- **Broad questions** (*compare the approaches…*, *what are the main ways…*, *limitations across these studies*) are
  also searched with up to three rewordings the answer model writes (about 1 s). They can only add papers the
  question itself missed; they're never shown to the model as evidence.

**Scanned PDFs:** a PDF whose pages are pictures has no text to search. The Library marks it 📷 (also when only some
pages are scanned) and offers **Read with OCR**: the text is recognised on this computer (RapidOCR, installed the
first time you use it - about 70 MB; then offline), about 8 seconds a page, with a progress bar and Cancel. Only that
paper is re-read, the PDF isn't changed, and the recognised text is kept in `data\ocr\` so re-reading the library
later doesn't redo it. Recognised text can contain mistakes: check quotes and numbers against the page.

**One readable file per paper:** `data\papers_md\` holds a Markdown file for each paper (details, abstract, full
text with `[p. 4]` page markers, tables and figures, references) and `INDEX.md` listing them all. They're kept up to
date with the index, so you - or any other AI tool - can read a paper without the PDF.

## Tabs
- **Ask** - chat with your papers (see answer styles below). Each **[n]** in an answer is a link: click it to jump
  to that source. Under each answer, **📑 Evidence from your papers** lists the sources, each marked **Cited** (used in
  the answer) or **Read, not cited** (given to the AI but not used), with the exact passage, **🔍 Show the page** shows the real PDF page with the passage highlighted (figures, tables and
  equations included), **📖 Open** opens it in Zotero at that page, and **❝ Cite** gives the citation.
- **Find** - instant search across every page, no AI needed. Best for "which papers talk about X?".
  Switch to **🖼 Tables & figures** to search the captions of every table and figure instead.
- **Library** - every paper: citations in all styles (including LaTeX), closest papers in your library, a
  **📘 Study guide**, its **🖼 tables and figures**, and a page viewer.
- **Bibliography** - collect references with **+ Bib**, reorder and remove them, and copy the formatted list.
  **Export files** downloads the list as text (.txt, in the current style), **BibTeX (.bib)** or **LaTeX (.tex**, a
  `thebibliography` block); with a LaTeX style the .bib is tuned to that template.
- **🧠 Models** - this computer's graphics, memory, processor and AI engine, and models to download (below).
- **⚙️ Settings** - appearance (themes), application updates, how search works, your research context, and where
  your data is kept (with buttons to open each folder).

## Tables and figures
Every captioned table and figure is found in each PDF (PyMuPDF's layout analysis matches each "Fig. 3" / "Table II"
caption to the picture or table next to it) and cropped from the page. Open one with **🔍 Open** to:
- see it full size, and for tables the **cells** as a table (⬇ CSV, opens in Excel);
- **⬇ PNG (300 dpi)**, **📖 open the PDF** at that page, and **❝ Cite** it ("[5, Fig. 3]", `\cite[Fig.~3]{key}`, plus
  a credit line for your own copy - reusing a published figure may need the publisher's permission);
- **🧠 Explain** it: the AI looks at the image, reads the caption and the passages that discuss it, and explains
  what it shows and what it means. **Ask** your own question about it too. Every number is checked against the whole
  paper: values read off the image by eye get a dotted grey underline (approximate), values written nowhere in
  the paper an orange one;
- **📋 Read the cells with AI** for tables printed as images (check the result against the image).

In Ask answers, a source passage that mentions "Fig. 3" or "Table 2" gets a **🖼 Show** toggle with those items.
Explaining figures needs a model marked 👁 with its vision switched on (see *Choosing the AI model*); set
`VISION = False` to turn vision off everywhere.

## LaTeX citations (IEEE and Elsevier)
Pick a LaTeX style under **Citation style** in the sidebar - **IEEE (IEEEtran)**, **Elsevier numbered** or
**Elsevier author–year** (both `elsarticle`). Every **❝ Cite** then gives:
- the command for your text: `\cite{smith2019microwave}` (or `\citep{...}` / `\citet{...}` for author-year), with
  the page or figure when you cite one (`\cite[p.~1240]{...}`, `\cite[Fig.~3]{...}`);
- the **BibTeX entry** tuned to that template's style file (IEEEtran has no DOI field, so the DOI goes in a note the
  way IEEE prints it; article numbers appear as "Art. no.");
- a ready **`\bibitem`** if you'd rather not use BibTeX.

The **Bibliography** tab gives the whole list as **references.bib** (use with `\bibliographystyle{IEEEtran}`,
`{elsarticle-num}` or `{elsarticle-harv}`) or as a **thebibliography** block, one `\cite{...}` for all of them, and
the preamble to use. Each paper keeps one citation key, unique across your library. Titles keep their capitalisation
from Zotero (braced, so the template can't lower-case "RF", "LSTM" or "pH"); accents and Greek letters are written
as LaTeX commands, so pdfLaTeX, XeLaTeX and Overleaf all accept them. With Elsevier's styles load `hyperref`
(their template already does): their DOI links need it.

## Answer styles (sidebar)
- **📘 Explain (starts in ~2 s, ~30 s in full)** - the answer, then *What this means* (terms, symbols, units,
  intuition), *How they got it* (method), and *Why it matters* for your work.
- **🔬 Careful (~45 s)** - a short answer; the model thinks first (capped) so numbers stay with the right paper.
- **⚡ Quick answer (~10 s)** - for simple look-ups.

(Times are for Qwen 3.5 9B on an 8 GB laptop GPU.)

## How to tell what came from your papers
- Sentences with a number like **[2]** (answers) or **(p. 4)** (study guides) come from your papers.
  Sentences without one are the model's own explanation from general knowledge - useful, but check it.
- **Automatic number check:** every number in a cited sentence is compared with the cited passage/page.
  Numbers found in no source are **underlined in orange**; numbers that are in a *different* source than the
  one cited get a **dotted blue** underline (hover to see which source - cite that one's page). It can't catch a
  real number from the page attached to the wrong quantity - so for anything going into your thesis, open the page.
- A small local model can still slip on details, physics or equations. `REFERENCE_NOTES` in `local_settings.py` is a
  short list of **reference facts** it must follow - add a line whenever you catch it getting something wrong
  (`local_settings.example.py` has an example set).

## Study guides
Library → pick a paper → **📘 Create a study guide** (1-2 minutes, saved). Sections: in one paragraph, the
problem, key concepts (glossary), method step by step, equations and models (with symbols and units, and the
page to look at - equations are clearest on the page itself), results, limitations, how it helps your work.

## Checks it does for you
- **Duplicates**: the same paper saved twice (two Zotero items, or Zotero + folder) is indexed once.
  PDFs under the same Zotero item (e.g. supplementary files) are kept separately.
- **Wrong PDF attached in Zotero**: if a PDF's printed DOI and title belong to a different paper than its Zotero
  item, it is cited by its own DOI and flagged in the Library tab.
- **Loose PDFs**: a DOI found on page 1-2 is only trusted if that DOI's title is printed there too.

## Settings
**In the app: ⚙️ Settings**
- **Appearance** - four themes: *Classic* (follows Windows light/dark), *Swiss Scientific Editorial*, *Modern
  Computational Lab* and *Industrial Architecture*. A theme changes straight away and is remembered
  (`data\settings.json`). They use fonts that come with Windows, so nothing is downloaded.
- **Application updates** - your version, check for updates, install.
- **How your papers are searched** - re-ranking on/off and its model (with downloads), rewordings for broad
  questions on/off, advanced numbers (passages the re-ranker reads, rewordings, matches merged), and re-reading
  papers indexed before 1.6 so their passages can run across pages. **Your research** - shows your research context
  (edit it in `local_settings.py`) and the **subject**: Engineering & Physical Sciences (default), Biomedical & Life
  Sciences, Social Sciences & Humanities or General research. The subject tunes what answers, Explain, study guides
  and figure explanations focus on; the evidence and citation rules are the same for all.
- **Privacy and storage** - what stays on the computer, the few things that use the internet, and the size and
  location of your papers, the app's data, models and engine, each with an **Open** button.

**In files**
- **`local_settings.py`** (your own, never uploaded - copy `local_settings.example.py` to start):
  `PAPERS_DIR`, `RESEARCH_CONTEXT` (a few lines about your work; Explain mode and study guides
  relate findings to it), `REFERENCE_NOTES`, `MODEL_DIRS` (more folders with models), and any other value from
  `config.py`.
- **`config.py`** (defaults): default citation style, passages per answer, `AUTO_QUIT_MINUTES`, `CONTEXT_LENGTH`
  (lowered automatically for a model that needs it), `REASONING_BUDGET` (caps how long the model thinks in Careful
  mode and for study guides), `CHAT_MODEL_NAME` (the model used until you pick one in the app).
- Restart the app after a change.

## Installing from the source code (developers)
`git clone https://github.com/Haider-Ontor/local-research-assistant.git`, then double-click
`Start Research Assistant.bat` as above - `tools\install.ps1` gets [uv](https://github.com/astral-sh/uv), which
installs Python 3.13 and `requirements.txt` into `.venv`. With your own Python 3.13 instead:
`py -3.13 -m venv .venv` and `.venv\Scripts\python -m pip install -r requirements.txt`. The app's setup page
downloads the rest. To set things up by hand instead: extract a llama.cpp Windows build (tested: b11899) into
`engine\`, put `nomic-embed-text-v1.5.Q4_K_M.gguf` and any GGUF chat model in `models\` (LM Studio's models are
found automatically), and copy `local_settings.example.py` to `local_settings.py`.

## What is not in this repository
Only the code is on GitHub. These stay on your computer (see `.gitignore`):
`local_settings.py` (your folders and research context) · `data\` (the search index with text from your papers,
the Zotero database copy, your bibliography, your model choice and theme, a Hugging Face token
if you added one, engine logs) ·
`engine\` and `models\` (large downloads) · `.venv\`, `tools\uv\` and `tools\python\` (Python, installed on first
start).

## Files
`app.py` (interface) · `themes.py` (themes and the app's styles) · `prefs.py` (settings saved by the app, in
`data\settings.json`) · `ui_settings.py` (⚙️ Settings tab) · `ui_setup.py` (setup page, 🧠 Models tab, updates) ·
`retrieval.py` (the search pipeline behind Ask: rewordings, re-ranking, passage mix) · `presets.py` (subject
presets for the prompts) · `ocr.py` + `ui_ocr.py` (scanned PDFs: detection, OCR, Library panel) · `rag.py` (search, answers, guides, page images,
number check) · `indexer.py` (PDF processing) · `figures.py` (tables and figures) · `models.py` (finding models,
GPU memory estimates) · `hardware.py` (graphics card, memory, engine build) · `catalog.py` + `catalog.json`
(suggested models) · `hub.py` (Hugging Face) · `downloads.py` (background downloads, engine install) ·
`firstrun.py` (first start) · `library.py` (Zotero, Crossref, arXiv) · `citations.py` (citation styles,
LaTeX/BibTeX) · `services.py` (AI engine) · `start.py` (startup) · `config.py` (defaults) ·
`local_settings.example.py` (template for your own settings) · `tools\install.ps1` (installs Python and the
libraries) · `tools\update_catalog.py` (rebuilds catalog.json) · `tools\bench_retrieval.py` (search benchmark on
your own questions) · `data\index.db` (the index; delete it to rebuild) ·
`data\bibliography.json` (your reference list) · `data\settings.json` (theme, search settings, subject) ·
`data\ocr\` (text recognised from scanned PDFs) · `data\engine-*.log` (engine logs).
