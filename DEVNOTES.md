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
