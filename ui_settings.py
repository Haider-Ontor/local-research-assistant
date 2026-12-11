"""The ⚙️ Settings tab: appearance (themes), application updates, how searching works, your research context, and
where everything is stored - with what does and doesn't use the internet."""
import os
from pathlib import Path
import streamlit as st
import config, themes, ui_setup

GB = 2 ** 30


def _size(path):
    """Total size of a file or folder in bytes (0 if it doesn't exist)."""
    p = Path(path)
    if p.is_file():
        return p.stat().st_size
    if not p.is_dir():
        return 0
    total = 0
    for root, _, files in os.walk(p):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


@st.cache_data(ttl=300, show_spinner=False)
def _sizes(paths):
    return {p: _size(p) for p in paths}


def _fmt(n):
    return f"{n / GB:.1f} GB" if n >= GB / 10 else f"{n / 2 ** 20:.0f} MB" if n >= 2 ** 20 else f"{n / 1024:.0f} KB"


def _open(path):
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        os.startfile(path)                      # Windows: opens the folder in File Explorer
    except Exception as e:
        st.toast(f"Couldn't open the folder: {e}")


# ---------------------------------------------------------------- sections
def appearance():
    st.markdown("### Appearance")
    st.caption("Changes straight away and is remembered. Every theme uses fonts that come with Windows, so nothing "
               "is downloaded.")
    now = themes.current()
    cols = st.columns(len(themes.THEMES))
    for col, (name, t) in zip(cols, themes.THEMES.items()):
        with col, st.container(border=True):
            st.markdown(f"**{t['label']}**")
            st.markdown(themes.swatch_html(name), unsafe_allow_html=True)
            if name == now:
                st.button("✓ In use", key=f"theme_{name}", disabled=True, width="stretch")
            elif st.button("Use this theme", key=f"theme_{name}", width="stretch", type="primary"):
                themes.choose(name)
                st.rerun()
            st.caption(t["about"])


def updates():
    st.markdown("### Application updates")
    ui_setup.updates_section()


def retrieval():
    st.markdown("### How your papers are searched")
    st.markdown(
        "- Every question searches **all** passages of **all** papers, by meaning and by keywords together; the best "
        "passage of each paper comes first, so answers draw on many papers.\n"
        "- Each passage is given to the AI with the text around it, and the papers that matched but didn't fit are "
        "listed under the answer.\n"
        "- **Passages per answer**, the **answer style** and the papers to search in are in the sidebar.")
    st.caption("Re-ranking the matches and searching with several rephrasings of a broad question are planned for a "
               "later version; they aren't in this one.")


def research():
    st.markdown("### Your research")
    ctx = (getattr(config, "RESEARCH_CONTEXT", "") or "").strip()
    if ctx:
        st.caption("What you work on - Explain mode, study guides and figure explanations relate findings to it:")
        st.code(ctx, language=None, wrap_lines=True)
    else:
        st.caption("You haven't described what you work on. Adding a few lines lets Explain mode, study guides and "
                   "figure explanations relate findings to your work.")
    st.caption(f"It's set as RESEARCH_CONTEXT in local_settings.py ({config.APP_DIR}); edit it there and restart "
               "the app. Subject presets (engineering, biomedical, social sciences, general) are planned for a later "
               "version.")


def storage():
    st.markdown("### Privacy and storage")
    st.markdown(
        "Your papers are read, searched and answered **on this computer**: the AI engine and the models run here, "
        "and your PDFs, their text, the search index, your questions and the answers never leave it.")
    with st.expander("What uses the internet, and when"):
        st.markdown(
            "- **Downloading** the AI engine and models - only when you press Download (from GitHub and Hugging Face).\n"
            "- **Looking up paper details** (title, authors, journal) on Crossref or arXiv for PDFs that aren't in "
            "Zotero - only the DOI or title is sent.\n"
            "- **Checking for app updates** on GitHub - only the version number is read.\n\n"
            "After the first setup the app works without an internet connection.")
    rows = [("Your papers folder", config.PAPERS_DIR, "PDFs you add are indexed from here"),
            ("App data", config.DATA_DIR, "search index, bibliography, study guides, settings"),
            ("AI models", config.MODELS_DIR, "models downloaded by the app"),
            ("AI engine", config.ENGINE_DIR, "llama.cpp")]
    if getattr(config, "USE_ZOTERO", False) and Path(config.ZOTERO_DIR).exists():
        rows.insert(1, ("Zotero library", config.ZOTERO_DIR, "read only - the app never changes it"))
    sizes = _sizes(tuple(str(p) for _, p, _ in rows))
    for i, (label, path, what) in enumerate(rows):
        c1, c2, c3 = st.columns([3, 6, 1.4], vertical_alignment="center")
        c1.markdown(f"**{label}**  \n<span class='ra-hint'>{what}</span>", unsafe_allow_html=True)
        c2.code(str(path), language=None)
        c3.button("📂 Open", key=f"open_{i}", on_click=_open, args=(str(path),), width="stretch",
                  help=f"{_fmt(sizes.get(str(path), 0))} · opens in File Explorer")
    st.caption("Folders, the AI model files and what you work on are set in local_settings.py; the theme is kept in "
               "data\\settings.json.")


def settings_tab():
    appearance()
    st.divider()
    updates()
    st.divider()
    retrieval()
    st.divider()
    research()
    st.divider()
    storage()


def open_button():
    """A '⚙️ Settings' button for the sidebar. It clicks the Settings tab in the page itself, so nothing reruns
    (an answer being written carries on), and scrolls to the top so the tab is in view."""
    st.html("""
<button class="ra-navbtn" id="ra-open-settings" type="button">⚙️ Settings</button>
<script>
(() => {
  const b = document.getElementById("ra-open-settings");
  if (!b || b.dataset.ready) return;
  b.dataset.ready = "1";
  b.addEventListener("click", () => {
    const tab = [...document.querySelectorAll('[data-testid="stTab"]')]
      .find(t => t.innerText.includes("Settings"));
    if (!tab) return;
    tab.click();
    tab.scrollIntoView({block: "nearest", inline: "nearest"});
    const main = document.querySelector('[data-testid="stMain"]');
    if (main) main.scrollTo({top: 0, behavior: "smooth"});
  });
})();
</script>""", unsafe_allow_javascript=True)
