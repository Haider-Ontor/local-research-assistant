# Research Assistant

**Ask your own research papers questions and get answers that cite the paper and page - with an AI that runs
entirely on your computer.**

**[⬇️ Download for Windows](https://github.com/Haider-Ontor/local-research-assistant/releases/latest/download/ResearchAssistant-Setup.exe)**
· one installer that sets up everything · Windows 10/11, 64-bit, no administrator rights ·
[all versions](https://github.com/Haider-Ontor/local-research-assistant/releases)

<p align="center">
  <a href="docs/demo.mp4"><img src="docs/demo.webp" width="100%"
     alt="30-second demo: asking a question about your own papers and getting an answer that cites each paper, on your own computer"></a>
  <br><sub>30-second demo, filmed on an NVIDIA RTX 5060 laptop GPU (the answer is sped up 3&times;) ·
  <a href="docs/demo.mp4">MP4 version</a></sub>
</p>

## What it does
- **Answers with evidence** - every claim points to a paper and page; click a citation to jump to the passage, and
  open the PDF page with it highlighted. Numbers are checked against the sources.
- **Searches your whole library** - every PDF in your papers folder and your Zotero library, by meaning and by
  keyword, with optional local re-ranking and rewordings for broad questions - and instant search with no AI at all.
- **Tables and figures** - finds every captioned table and figure, and the AI explains what it shows.
- **References** - IEEE, Harvard, APA 7, BibTeX and LaTeX (IEEEtran, Elsevier); export a bibliography as .txt,
  .bib or .tex.
- **Private** - your papers, questions and answers never leave the computer; it works offline after setup.
- **Picks a model for your computer** - suggests, downloads and runs open models (Qwen, Gemma, Mistral, GLM and
  any GGUF model from Hugging Face) on NVIDIA, AMD or Intel graphics, cards or integrated.
- **Works for your field** - presets for engineering, biomedical, social sciences and general research; scanned
  PDFs can be read with optional OCR on this computer.
- **Four themes**, automatic updates, and a guided first start.

## Install
1. **[Download `ResearchAssistant-Setup.exe`](https://github.com/Haider-Ontor/local-research-assistant/releases/latest/download/ResearchAssistant-Setup.exe)** and run it. Windows may say "Windows protected your
   PC" (the installer isn't code-signed): *More info → Run anyway*.
2. Pick a folder that OneDrive doesn't sync. The installer sets up Python, the libraries and the AI engine inside it
   (5-10 minutes).
3. The app opens in your browser: choose your papers folder and press **Download and set up** for the suggested
   model. Next time, use the **Research Assistant** shortcut.

## Hardware
- **Needs:** Windows 10 or 11 (64-bit), internet for the first setup, and 1-20 GB of disk space for a model
  (about 7 GB for the suggested one on an 8 GB graphics card).
- **Graphics (optional, faster):** NVIDIA (CUDA), AMD Radeon and Intel Arc (Vulkan) - dedicated cards and the
  graphics built into Ryzen and Core Ultra processors. Without one, the AI runs on the processor, more slowly.
- Tested on an RTX 5060 laptop GPU (8 GB) and the Radeon 780M integrated in a Ryzen 7 260.

## More
- **[Full guide](docs/GUIDE.md)** - installing by hand, models, adding papers, how answers are checked, LaTeX,
  settings, files and developer setup.
- [Releases and release notes](https://github.com/Haider-Ontor/local-research-assistant/releases) ·
  [Report a problem](https://github.com/Haider-Ontor/local-research-assistant/issues)

## Licence
The code is released under the [MIT licence](LICENSE). It depends on software with its own licences:
[PyMuPDF and PyMuPDF4LLM](https://pymupdf.io/) are AGPL-3.0 (or an Artifex commercial licence), llama.cpp is MIT,
Streamlit is Apache-2.0, and each AI model has its own licence (see its download page). If you share a packaged
copy of the whole app, check what those licences ask of you.
