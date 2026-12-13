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
    import downloads, indexer, retrieval as rt
    st.markdown("### How your papers are searched")
    st.markdown(
        "- Every question searches **all** passages of **all** papers, by meaning and by keywords together; the best "
        "passage of each paper comes first, so answers draw on many papers.\n"
        "- **Re-ranking** (optional): a small local model reads the best matches next to your question and puts the "
        "ones that really answer it first.\n"
        "- **Broad questions** (\"compare the approaches…\", \"what are the main ways…\") are also searched with a few "
        "rewordings the local AI writes, so papers that use other terms are found too. They're only used to search; "
        "answers still come from your papers alone.\n"
        "- **Passages per answer**, the **answer style** and the papers to search in are in the sidebar.")
    s = rt.settings()

    st.markdown("#### Re-ranking")
    state, detail, model, gpu = rt.rerank_state()
    where = "on the graphics chip" if gpu else "on the processor"
    if state == "ready":
        st.success(f"On - {model['name']}, {where}.", icon="✅")
    elif state == "starting":
        st.info(f"Starting {model['name']} {where}…", icon="⏳")
    elif state == "failed":
        st.error(f"{model['name']} didn't start, so answers use the normal search.", icon="⚠️")
        with st.expander("Details"):
            st.code(detail or "(no log)", language=None)
    elif state == "no-model":
        st.info("Not installed: download a re-ranking model below to use it. Until then the normal search is used.",
                icon="ℹ️")
    elif state == "off":
        st.caption("Off: answers use the normal search.")
    else:
        st.caption(f"{model['name']} isn't running yet.")
    have = rt.installed_rerankers()
    on = st.toggle("Re-rank the passages search finds", value=bool(s["rerank"]) and bool(have), disabled=not have,
                   key="set_rerank", help="Adds about a tenth of a second with a graphics chip. Short look-ups of a "
                                           "word or two skip it.")
    if have and on != s["rerank"]:
        rt.save(rerank=on)
        rt.autostart()
        st.rerun()
    if have and len(have) > 1 and on:
        ids = ["auto"] + [r["id"] for r in have]
        names = {"auto": "Automatic (best one that's fast here)", **{r["id"]: r["name"] for r in have}}
        pick = st.radio("Model", ids, index=ids.index(s["rerank_model"]) if s["rerank_model"] in ids else 0,
                        format_func=names.get, horizontal=True, key="set_rerank_model")
        if pick != s["rerank_model"]:
            rt.save(rerank_model=pick)
            rt.autostart()
            st.rerun()
    if have and on and state in ("stopped", "failed") and st.button("Start re-ranking now", key="set_rerank_start"):
        rt.autostart()
        st.rerun()
    missing = [r for r in config.RERANKERS if r not in have]
    if missing:
        cols = st.columns(len(missing))
        for c, r in zip(cols, missing):
            with c.container(border=True):
                st.markdown(f"**{r['name']}** · {r['size'] / 2 ** 20:,.0f} MB")
                st.caption(r["about"])
                job = next((j for j in downloads.jobs() if j.title == r["name"] and j.active), None)
                if job:
                    st.progress(job.fraction(), text=f"Downloading… {job.fraction():.0%}")
                elif st.button(f"⬇️ Download ({r['size'] / 2 ** 20:,.0f} MB)", key=f"set_dl_{r['id']}", width="stretch"):
                    files = [{"url": r["url"], "dest": str(rt.reranker_path(r)), "size": r["size"], "sha256": r["sha256"]}]
                    downloads.start(r["name"], files, after=lambda job: rt.autostart())
                    st.rerun()

    st.markdown("#### Broad questions")
    mq = st.toggle("Also search broad questions with a few rewordings", value=bool(s["multi_query"]), key="set_mq",
                   help="The answer model writes the rewordings, which adds 1-2 s to broad questions only.")
    if mq != s["multi_query"]:
        rt.save(multi_query=mq)
        st.rerun()

    with st.expander("Advanced"):
        c1, c2, c3 = st.columns(3)
        cand = c1.slider("Passages the re-ranker reads", 10, 60, s["candidates"], 5, key="set_cand",
                         help="More finds more, but takes longer.")
        mx = c2.slider("Rewordings at most", 1, 3, s["max_queries"], key="set_mx")
        depth = c3.slider("Matches merged per search", 60, 400, s["depth"], 10, key="set_depth",
                          help="How many of the best matches by meaning and by keywords are combined. More lets "
                               "broad questions reach more papers.")
        if (cand, mx, depth) != (s["candidates"], s["max_queries"], s["depth"]):
            rt.save(candidates=cand, max_queries=mx, depth=depth)
        if st.button("Reset to the defaults", key="set_search_reset"):
            rt.save(**rt.DEFAULTS)
            st.rerun()

    st.markdown("#### Passages that run across pages")
    try:
        new, total, asked = indexer.page_span_status()
    except Exception:
        new, total, asked = 0, 0, False
    if total and new < total:
        st.caption(f"{new:,} of {total:,} passages were read with this version, which completes a sentence cut at "
                   "the foot of a page and keeps a table carried over to the next page together (cited as pp. 12–13). "
                   "The rest still work as before.")
        if asked:
            st.info("The papers will be re-read the next time you press **🔄 Check for new papers** in the sidebar "
                    "(a few minutes; your notes, study guides and metadata are kept).", icon="🔄")
        elif st.button("Re-read my papers this way", key="set_reread",
                       help="Keeps every paper's metadata, study guide and figures; only the passages are rebuilt."):
            indexer.request_reread()
            st.rerun()
    elif total:
        st.caption("All passages were read this way: sentences cut at the foot of a page are completed and tables "
                   "carried over stay together.")


def research():
    import presets
    st.markdown("### Your research")
    st.markdown("**Subject**")
    st.caption("What answers, Explain mode, study guides and figure explanations pay attention to. The evidence rules "
               "are the same for every subject: answers come only from your papers, every claim is cited, and the AI "
               "says when your papers don't cover something.")
    keys = list(presets.PRESETS)
    now = presets.current()
    pick = st.radio("Subject", keys, index=keys.index(now), key="set_preset", label_visibility="collapsed",
                    format_func=lambda k: presets.PRESETS[k]["label"] + (" (default)" if k == presets.DEFAULT else ""),
                    captions=[presets.PRESETS[k]["about"] for k in keys])
    if pick != now:
        presets.choose(pick)
        st.toast(f"Subject: {presets.PRESETS[pick]['label']} - used from the next answer.")
    st.markdown("**What you work on**")
    ctx = (getattr(config, "RESEARCH_CONTEXT", "") or "").strip()
    if ctx:
        st.caption("What you work on - Explain mode, study guides and figure explanations relate findings to it:")
        st.code(ctx, language=None, wrap_lines=True)
    else:
        st.caption("You haven't described what you work on. Adding a few lines lets Explain mode, study guides and "
                   "figure explanations relate findings to your work.")
    st.caption(f"It's set as RESEARCH_CONTEXT in local_settings.py ({config.APP_DIR}); edit it there and restart "
               "the app. Study guides already written keep the subject they were written with.")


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
