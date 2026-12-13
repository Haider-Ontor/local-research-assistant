# Developer notes (handoff)

State of the project, so work can continue in a new session without the chat history.

## Releases
- v1.0.0 one-click install (uv bootstrap, first-run setup, 🧠 Models tab, hardware-based model suggestions).
- v1.1.x a Rewrite tab; from v1.3.0 it is a private add-on kept off GitHub (writing.py, ui_writing.py and
  DEVNOTES-private.md are git-ignored; the tab shows when local_settings.py has REWRITE_TAB = True).

## Testing
- UI: `streamlit.testing.v1.AppTest.from_file("app.py")`.
- Screenshots: Playwright with Edge (`channel="msedge"`) against the running app at 127.0.0.1:8510.
- The app must be started from the desktop shortcut (or `explorer.exe "<shortcut>.lnk"`) to use the GPU; started
  from the cloud AI's desktop shell it runs on the processor (the sandbox hides CUDA).

## Library coverage + paper files (2026-11-18)
- `paper_files.py`: one Markdown file per paper in `data/papers_md/` + `INDEX.md`; called at the end of
  `indexer.update_index` (rewrites only changed papers, removes stale ones). `paper_files.export()` to run by hand.
- Ask (app.py): search with per_paper=1 over the whole library first (best passage of each paper), then 2nd passages;
  `rag.expand_hits(..., wide=3)` widens only the top 3 so ~10 papers fit in a 16k context (was ~3).
  Papers that matched but didn't fit: `msg["also"]`, shown by `also_relevant()`.
- Follow-up questions only borrow the previous question's words when they start like a follow-up ("and", "what
  about", "it", ...), so the same question always searches the same way.

## Installer + updates (v1.2.0, 2026-11-22)
- `VERSION` holds the version. Release = bump VERSION, commit, `git tag vX.Y.Z`, push the tag: GitHub Actions
  (`.github/workflows/release.yml`) builds `ResearchAssistant-Setup.exe` with Inno Setup
  (`installer/ResearchAssistant.iss`, per-user install in %LOCALAPPDATA%\ResearchAssistant, no admin) and
  `ResearchAssistant.zip` (git archive), creating the release from `installer/RELEASE_NOTES.md` if needed.
- `updater.py` + `ui_setup.update_panel()` (sidebar; split in v1.5.0, see below): checks the latest GitHub release (cached 6 h), installs the zip
  over the app (sha256-checked; never touches data, engine, models, .venv, tools/uv, tools/python, local_settings.py),
  or runs `git pull --ff-only` in a git checkout. New requirements install on the next start (install.ps1 hash check).

## Installer does the whole setup (v1.2.1, 2026-11-22)
- The installer's [Code] (ssPostInstall) runs `tools\install.ps1 -NoShortcut` (Python + libraries) and then
  `start.py --install-engine` (hardware.engine_build -> downloads.install_engine, waits), hidden, output appended to
  `install-log.txt`. On failure it says the app finishes on first start (the .bat and setup page still do both).
- llama.cpp needs msvcp140/vcruntime140(_1).dll. The workflow copies Visual Studio's redist CRT DLLs into
  `runtime\x64` and `runtime\arm64` (git-ignored) before building; they go into the installer and are appended to
  ResearchAssistant.zip. `downloads.add_runtime()` copies them next to the engine (on engine install and in
  `services.ensure_llm`); it does nothing when `runtime\` is absent (git checkouts).
- Installer: ArchitecturesAllowed/InstallIn64BitMode=x64compatible (64-bit {sys}/{cmd}), MinVersion=10.0.
- `RedirectionGuard=no` in the .iss: Setup's children inherit Inno Setup's RedirectionGuard mitigation, and uv's
  Python minor-version junction then fails with error 448 (v1.2.1; ExecAsOriginalUser didn't help in v1.2.2 because a
  non-elevated Setup runs it like Exec). The mitigation matters for elevated installs; this one is per-user.
- hardware.detect(): if nvidia-smi fails (it said "insufficient permissions" from the cloud AI's desktop shell), the
  NVIDIA card comes from the registry and its CUDA version from DriverVersion (32.0.15.8180 -> 581.80). Before, an
  AMD/Intel integrated GPU listed first made the NVIDIA card be skipped -> cpu engine (fixed in 1.2.4).
- Tested by a silent install on the laptop into %TEMP% (setup /VERYSILENT /DIR=... /TASKS=""), then unins000 /VERYSILENT.

## Public download link + Rewrite made private (v1.3.0, 2026-11-22)
- The installer is named `ResearchAssistant-Setup.exe` (no version), so https://github.com/Haider-Ontor/local-research-assistant/releases/latest/download/ResearchAssistant-Setup.exe
  always gives the newest one; README starts with that link.
- Rewrite tab: see the Releases line above. Old releases (<= v1.2.4) and git history still contain writing.py.

## AMD Radeon + Intel Arc (v1.4.0, 2026-11-23)
- hardware._classify: AMD names without RX/Pro/VII/FirePro/Instinct = integrated (Ryzen graphics; UMA carve-out can be
  large, so the name decides); Intel < 2 GB own memory = integrated. Integrated total = own + RAM/2 (Windows' shared
  limit); models.gpu() replaces it with the engine's own figure (`llama-server --list-devices`). Usable: cards >= 2 GB;
  integrated Radeon or Arc with >= 7.5 GB RAM; never Intel UHD/Iris Xe. Order: card > integrated, NVIDIA, memory.
- services._device(): `--device <id>` for both servers when the engine lists 2+ devices (else llama.cpp splits the
  model over iGPU + dGPU); `--device none` when no usable chip. Device matched to the Windows name by shared words.
- catalog: rocm (llama-*-win-rocm-*.zip) and sycl builds, optional; default for AMD/Intel stays vulkan.
- Laptop test: Ryzen 7 260 / Radeon 780M (Vulkan0, 8327 MiB) ran Qwen3.5-9B Q4_K_M fully on the iGPU:
  pp1024 143 t/s, tg 5.7 t/s (processor only: pp512 64, tg 4.0). Integrated graphics keeps 1.5 GB spare (models.plan)
  and uses the engine's free figure: without that, chat + search model + vision ran out of shared memory. (This shell can't see the RTX 5060 through Vulkan or nvidia-smi - sandbox.)

## Demo video (2026-12-10)
- `docs/demo.mp4` (1080p, 1:47) and `docs/demo-preview.gif` (25 s, for the README). Story cards were drawn as HTML and
  filmed frame by frame; the app parts are real screenshots of the running app (Edge driven by Playwright), joined with
  ffmpeg. Recorded with GLM-4.6V-Flash on the processor (the GPU wasn't reachable from the recording session), so the
  wait before the answer is skipped and the answer is marked "sped up 13x" in the video.
- 2026-12-10 (later): replaced by a 30-second cut filmed on the RTX 5060 (app started from the desktop shortcut,
  so CUDA was visible; GLM-4.6V-Flash, Quick answer 18 s real time, shown at 2.5x). Topics kept to the load-forecasting
  papers. README shows docs/demo.webp (1080p, 30 fps animated WebP, plays inline on GitHub) linking to docs/demo.mp4.
  The Ask tab's example questions and the Find placeholders were made field-neutral at the same time.

## UI redesign, themes and Settings (v1.5.0, 2026-12-11)
Roadmap phase 2 (UI/UX). Implemented:
- `prefs.py`: settings the app saves itself, in `data/settings.json` (atomic write; bad file -> defaults). Only
  `theme` so far. `data/` is kept by the updater.
- `themes.py`: `THEMES` = classic (Streamlit default + blue, follows OS light/dark), swiss, lab, industrial. Each
  has Streamlit `theme.*` options, CSS variables and extra CSS; `BASE_CSS` (placeholder `@@VARS@@`, not % formatting -
  the CSS contains `50%`) holds all app CSS (was inline in app.py). `themes.apply()` runs right after
  set_page_config: `sync()` sets the options with `streamlit.config.set_option(..., "themes.py")` and reruns once if
  they changed (Streamlit re-sends the theme every run, so this switches live with no restart; the options are
  process-wide, fine for a single-user local app). `start.py` passes `themes.cli_args()` so the first page already
  has the saved theme. Fonts are Windows system fonts only (offline). Streamlit 1.66 tab DOM: `div[data-testid=stTab]`,
  not `button[role=tab]`.
- `ui_settings.py`: ⚙️ Settings tab - Appearance (theme cards), Application updates (`ui_setup.updates_section`),
  Search (explains current retrieval; re-ranking etc. are marked as planned), Research context (read-only; edited in
  local_settings.py), Privacy and storage (what uses the internet; folder sizes with Open buttons).
- `ui_setup.py`: `update_panel` split into `updates_section()` (Settings) and `update_notice()` (sidebar, only when an
  update exists); `hardware_summary()` tiles on the Models tab; first-run page has step chips and a privacy note.
- `app.py`: top bar (title, library counts, status pills for the AI engine and the device); sidebar grouped into AI
  model / Answers / Search in / Library; Ask has example questions in the empty state, `[n]` citations become links
  (`_link_citations`, only outside HTML tags, only numbers <= number of sources) that jump to `#src-<msg>-<n>`
  anchors; sources are labelled Cited / Read, not cited; Find puts the search box first; Bibliography separates
  Export files (.txt / .bib / .tex) from the formatted list; tabs gained ⚙️ Settings (always last).
- README shortened; the detail moved to `docs/GUIDE.md`.
Validation:
- AppTest: all four themes run without exceptions and set the expected options; Settings tab present; choosing a
  theme saves it; example buttons, export buttons and sidebar sections present.
- Screenshots (Playwright, 1440x900) of every tab in every theme; first-run page rendered on its own (port 8511).
- Real answer on the RTX 5060 (Swiss theme): 46 citation links, sources labelled, clicking a citation scrolls its
  source to the top of the window.
- Not tested: OS dark mode with Classic, other window sizes, the update install itself after the split (same code
  path as before), first-run download flow end to end.
- Demo video re-filmed in the new UI (2026-12-11): RTX 5060, GLM-4.6V-Flash (the model choice was pointed at GLM in
  data/model_choice.json for filming and restored afterwards), Modern Computational Lab theme, Quick answer (~12-16 s
  real time, shown at 3x), plus a citation click that jumps to its source and a Tables & figures search. 29.5 s.
  Filmed with Playwright/Edge at 1920x1080 (frames + times.json), composed with the same scripts as before
  (story cards as HTML, ffmpeg). docs/demo.webp is the 1080p 30 fps animated WebP (q 72).
- Fixed while filming: the Ask empty state is now one container, so the first question replaces it at once; before,
  the example buttons stayed on screen, faded, below the answer until it finished.

## Retrieval quality: cross-page passages, re-ranking, multi-query (v1.6.0, 2026-12-12)
Roadmap phase 1. Flow (retrieval.retrieve, used by Ask and tools/bench_retrieval.py):
1. Question (or follow-up + previous question). 2. [broad questions only] up to 3 rewordings from the answer model
   (`expand_queries`: thinking off, 12 s timeout, no retries; [] on any failure). 3. Hybrid search per query
   (`rag.Index.search`, vectors + FTS5 merged by RRF; `depth` = how many of each are merged: 150 library-wide, 60 for
   one paper - was 60 everywhere). 4. Library-wide mix (`select`): best passage of each paper (≤10 papers) first,
   then second passages - identical to 1.5 when everything is switched off (benchmark checks this: 11/11).
   Rewordings can only ADD papers (≤3, `ADD_PAPERS`), inserted after the question's own papers; they're never shown
   to the answer model. 5. [optional] re-ranking (`rerank`): each chosen paper's best passage, then round-robin its 2nd, 3rd,
   4th passages in search order (≤ `candidates` in all, default 30, each read as one window, or as its first and last 800 characters when long, best score counts) go to llama-server
   `/v1/rerank`; each paper's best-scoring passage is used, papers ordered by it, then 2nd passages; same number of
   passages as without it. The SET of papers doesn't change (an earlier version let the re-ranker choose papers too:
   broad-question recall fell from 96% to 95% while single-paper precision rose less). Skipped for questions < 4 words, < 3 hits,
   or when the re-ranker isn't ready; any error -> unchanged order. 6. `rag.expand_hits` (passages either side).
- Re-ranker engine: third llama-server (`services.start_reranker`, port 18433, `--reranking -c 8192 -np 4`), started
  in the background by `retrieval.autostart()` (first page view with the engine up, after a model switch, from
  Settings, after its download). Not part of `services.api_up()`: the app works without it. Models in
  `config.RERANKERS` (size + sha256 checked): BGE Reranker v2 M3 Q4_K_M (418 MB, multilingual) and Jina Reranker v1
  Tiny EN Q8_0 (35 MB). Auto choice (`choose_reranker`): BGE on the GPU when the room left after the answer model
  (models.plan estimate, minus 350 MB, 1.5 GB on integrated) is ≥ 900 MB; else Jina on the CPU; else BGE on the CPU.
  States shown in Settings: ready / starting / failed (log tail) / off / no-model / stopped.
- Speed notes (RTX 5060 laptop, BGE): ~30 ms per passage at 1800 chars, ~15 ms at 900; more slots (-np 8/16) didn't
  help (tested with Jina on the CPU: slower). Jina Tiny on the CPU is about as fast as BGE on this GPU.
- Broad-question detector (`is_broad`): ≥ 6 words, not about one paper, no look-up words (table, figure, how many…),
  and either the library ("these papers", "across my studies", "the literature") or a family of methods ("compare",
  "main ways", "which … methods", "limitations of"). On the benchmark it fires on 7/11 broad questions and 0/15
  look-ups. The first version (any "compare/across/methods" word) fired on single-fact questions and cost them.
- Cross-page passages (indexer.md_chunks + `continues`): at a page change, if the page's last text block (skipping
  footnote-like blocks: e-mails, "Corresponding author", ©, licence, URLs, received/accepted dates) is cut
  mid-sentence (no closing punctuation - a closing bracket doesn't count - and the next page's first block starts
  lower-case, or the line ended with a hyphen), the footnotes are dropped and the REST OF THAT SENTENCE
  (`_first_sentence`, abbreviation-aware) is appended to it; that passage becomes page_start..page_end, and the rest
  of the block starts the next page's passage as before. A table carried over (same column count) joins whole (up to
  3x CHUNK_WORDS). Bare printed page numbers are dropped from all text. Headings, captions ("Fig. 3"), lists and new
  sentences never join. Pieces are now (page_start, page_end, is_ref, text).
  History: a first version moved whole paragraphs across (up to 1.6x CHUNK_WORDS). After re-reading the whole
  library it found the split paragraphs (cross-page benchmark 0% -> 50%) but single-fact precision fell (with the
  new search: right page first 80% -> 67%, reaches the model 87% -> 73%): longer, mixed passages match specific
  questions worse, and re-ranking reads only the start of a passage. Reading a long passage's start AND end in the
  re-ranker (`windows`) cost ~2x the time and didn't recover it, so it's off.
- Schema: `chunks.page_start`, `chunks.page_end` (INTEGER, NULL = only `page`), added by `indexer.migrate()` (ALTER
  TABLE on connect; rag reads `coalesce(page_end, page)` and falls back if the column is missing). `page` stays =
  start page. No re-index needed: old passages keep working; new/changed papers get ranges. Settings offers
  "Re-read my papers this way" (`indexer.request_reread` -> kv 'reread'=1 -> next update_index re-reads every paper,
  keeping ids, metadata, guides, figures). INDEX_VERSION unchanged (2) on purpose.
- Page ranges shown: Ask sources and Find snippets use `rag.range_label(span)` ("pp. 12–13"); excerpts given to the
  model already used the widened range. The page viewer still shows the first page of a cross-page passage.
- Settings (`data/settings.json` → "search"): rerank, rerank_model ("auto" | id), multi_query, max_queries (1-3),
  candidates (10-60), depth (60-400). Defaults: on, auto, on, 3, 30, 150.
- Benchmark: `tools/bench_retrieval.py` (public) + `data/bench/questions.json` (private: questions about the owner's
  own library). 26 questions: 14 single-paper facts + 1 table (scored on paper AND page: hit@1, hit@3, MRR, reaches
  the model at all) and 11 broad questions (share of expected papers that reach the model). Scored after the context
  budget (rag.fit_hits). Needs the app running (keep a page open: it quits 10 min after its last tab).
- Results (2026-12-12, RTX 5060 laptop, Qwen3.5-9B answer model, BGE re-ranker on the GPU; 28 questions; scores are
  what reaches the answer model after the context budget). "Right page 1st / top 3 / reaches" = single-paper facts
  and one table (15); "papers" = broad questions (11), share of expected papers in the answer's passages.

  | index / pipeline                          | right page 1st | top 3 | reaches | papers | search time (median) |
  |-------------------------------------------|----------------|-------|---------|--------|----------------------|
  | existing index, 1.5 search                | 67%            | 73%   | 80%     | 90%    | 0.03 s               |
  | existing index, deeper search only        | 67%            | 73%   | 80%     | 96%    | 0.03 s               |
  | existing index, + rewordings              | 67%            | 73%   | 80%     | 99%    | +0.7-1.3 s, broad Qs |
  | existing index, + re-ranking              | 80%            | 87%   | 87%     | 96%    | +0.45-0.6 s          |
  | existing index, 1.6 (all on)              | 80%            | 87%   | 87%     | 100%   | 0.7 s                |
  | re-read with 1.6 chunker, 1.5 search      | 60%            | 67%   | 73%     | 90%    | 0.03 s               |
  | re-read with 1.6 chunker, 1.6 (all on)    | 80%            | 87%   | 87%     | 100%   | 0.7 s                |
  | re-read with the 1.5 indexer, 1.5 search  | 60%            | 67%   | 73%     | 90%    | 0.03 s               |
  | re-read with the 1.5 indexer, 1.6 search  | 80%            | 87%   | 87%     | 99%    | 0.7 s                |

  Re-reading costs the 1.5 search 7 points whichever indexer does it (same 4,452 passages with the 1.5 indexer):
  the search vectors computed today differ from the ones in the index built in November (engine build). The 1.6
  chunker scores the same as the 1.5 one; 1.6 search gains 13-20 points on every version of the index.

  Generation speed with the re-ranker loaded on the GPU: 25.1 tok/s; without: 24.8 (no slowdown). Answer-model
  rewordings: ~0.7-1.3 s (thinking off). Re-ranking 30 passages × 900 chars ≈ 0.45-0.6 s.
- Limits: the benchmark is small (one question = 6-7 points) and about one library; re-ranking slows search by ~0.5 s
  on this laptop and more on a CPU-only computer (there Jina Tiny is chosen); the rewordings need the answer model
  (skipped while it's down); the page viewer highlights only the first page of a cross-page passage; existing
  indexes only get cross-page passages after "Re-read my papers this way" (or for new/changed papers).
- Manual test: Settings → How your papers are searched shows "On - BGE Reranker v2 M3, on the graphics chip" once
  downloaded; ask a broad question (e.g. "Compare the approaches used across my papers") - the caption under the
  answer says "searched N ways · re-ranked"; a short look-up says only "re-ranked"; switch both off - the caption
  has neither and answers are as in 1.5; stop the re-ranker (Task Manager, the llama-server on port 18433) - answers
  still come, Settings shows it failed/stopped with "Start re-ranking now".

## Subject presets and optional OCR (v1.7.0, 2026-12-13)
Roadmap phase 3.
- presets.py: every prompt is one template with «SLOTS» (rag.SYSTEM, SYSTEM_EXPLAIN, GUIDE_PROMPT, NOTES_PROMPT,
  figures.FIG_PROMPT), filled by `presets.fill()` at call time from the saved preset (data/settings.json "preset";
  missing/unknown -> "engineering"). Slots: who the researcher is, what "exact details" are, what a method looks
  like, what background knowledge is, example units/notes, plus FOCUS - extra field rules (empty for Engineering).
  The evidence rules are shared text. tests/test_presets.py checks: Engineering == the 1.6 prompts character for
  character (tests/data/prompts_v1_6.json), every preset keeps the core rules, no slot left unfilled. Picker:
  ⚙️ Settings → Your research (takes effect from the next answer; existing study guides keep their wording).
- ocr.py: `check(doc)` per paper - a page is "scanned" when it has < OCR_PAGE_WORDS (25) words and images cover
  >= 40% of it; OCR is suggested when the paper has < OCR_MIN_WORDS (80) words AND at least half its pages are
  scanned, or when >= OCR_SCANNED_SHARE (30%, min 2) of its pages are scanned (config.py). A short PDF with real
  text and no page pictures isn't flagged; nor is one full-page figure. Stored as JSON in the new `papers.ocr`
  column (indexer.migrate), filled at indexing, and for older papers by `indexer.check_scans` (in update_index and
  once in the background at app start; it bumps updated_at only for flagged papers so the Library reloads).
  On the owner's library: exactly the 2 'no-text' papers flagged, 0 of 103 text papers.
- OCR engine: RapidOCR 3.x (`rapidocr`, Apache-2.0, PP-OCR models inside the wheel, onnxruntime - already present
  via pymupdf). rapidocr_onnxruntime doesn't support Python 3.13. Installed on first use into the app's venv with
  tools/uv (`ocr.install`), ~10 s; then offline (tested with no route to model hosts). Pages rendered at
  OCR_DPI=200; snippets with score < 0.5 dropped; reading order handles two columns (`_lines`). ~6-9 s a page on
  the Ryzen 7 260 CPU.
- pymupdf4llm OCRs pages by itself once an OCR engine is installed ("Using RapidOCR & Tesseract..."): md_segments
  now calls to_markdown(..., use_ocr=False) (2.0 and 2.2 both accept it), so OCR only happens when asked for.
- Job (`ocr.start`, one at a time, background thread): install if needed -> recognise the scanned pages (all pages
  for a no-text paper) with progress/ETA and Cancel (checked between pages; cancel writes nothing) -> save
  data/ocr/<sha1>.json (atomic) -> `indexer.rechunk` that paper only (keeps id, metadata, study guide, figures);
  any exception rolls the transaction back, so the old passages stay. extract_pieces(doc, ocr_pages) replaces only
  the recognised pages' passages; index_one/rechunk reuse the saved text for the same file (sha1), so a re-read of
  the library keeps OCR results. ui_ocr.py: Library notice, 📷 status column, per-paper panel with a 1 s fragment.
- Tested on the laptop: both scanned papers read (5 pages: 3,934 words, 22 passages, 62 s incl. install; 7 pages:
  5,249 words, 29 passages, 41 s); questions about them now rank them first; Cancel after 2 of 7 pages left the
  paper unchanged with no saved text; a simulated failure while storing (search model "stopped") left the paper's 22
  passages and keyword rows untouched. tests/test_ocr.py: detection rules, page replacement, column order.
- Not tested: OCR on a GPU (RapidOCR here is CPU-only), non-English scans (the bundled models are Chinese/English),
  very large scans (time grows linearly), the in-app install with no internet (fails with a message; paper unchanged).
