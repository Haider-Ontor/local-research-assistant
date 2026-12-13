"""Library: scanned PDFs and "Read with OCR" (ocr.py does the work)."""
import streamlit as st

import ocr

SECONDS_PER_PAGE = 8          # RapidOCR on a laptop processor (Ryzen 7 260: 6-9 s a page at 200 dpi); an estimate only


def needs(p):
    """True when OCR would help this paper and hasn't been done."""
    o = p.get("ocr") or {}
    return (o.get("suggest") or p.get("status") == "no-text") and not o.get("done")


def status_label(p):
    o = p.get("ocr") or {}
    if o.get("done"):
        return "📷 text recognised"
    if p.get("status") == "no-text":
        return "📷 scanned - OCR"
    if o.get("suggest"):
        return f"📷 {len(o.get('scanned', []))} scanned pages"
    return ""


def library_notice(papers):
    todo = [p for p in papers.values() if needs(p)]
    if todo:
        st.info(f"**{len(todo)} paper{'s' if len(todo) > 1 else ''} look{'' if len(todo) > 1 else 's'} scanned** "
                "(marked 📷): their pages are pictures, so search can't read them. Select one and press **Read with "
                "OCR** to recognise the text on this computer.", icon="📷")


def _minutes(pages):
    m = max(1, round(pages * SECONDS_PER_PAGE / 60))
    return f"about {m} minute{'s' if m > 1 else ''}"


def paper_panel(pid, p):
    """The OCR box on a paper's page in the Library (only for papers it applies to)."""
    o = p.get("ocr") or {}
    j = ocr.job(pid)
    if not (needs(p) or o.get("done") or j):
        return
    if j and j.active:
        _progress(pid)
        return
    if j and j.state == "done" and o.get("done"):       # (a paper read again since then shows its new state only)
        st.success(j.message, icon="✅")
    elif j and j.state == "failed":
        st.error(j.message, icon="⚠️")
    elif j and j.state == "cancelled":
        st.info(j.message or "Cancelled - nothing was changed.", icon="ℹ️")
    if o.get("done") and not needs(p):
        st.caption("📷 This paper's scanned pages were read with OCR (text recognition), so search can see them. "
                   "Recognised text can contain mistakes - check quotes and numbers against the page.")
        return
    pages = len(o.get("scanned") or []) or p.get("n_pages") or 1
    with st.container(border=True):
        why = o.get("why") or "it has almost no selectable text - it's probably a scan"
        st.markdown(f"**📷 This PDF looks scanned:** {why}, so search can't read {'it' if p.get('status') == 'no-text' else 'those pages'}.")
        st.caption(f"**Read with OCR** recognises the text on {pages} page{'s' if pages > 1 else ''} on this computer "
                   f"({_minutes(pages)}), then adds it to search. The PDF isn't changed, and you can cancel at any "
                   "time." + ("" if ocr.available() else " The first time, it installs text recognition (RapidOCR, "
                                                       "about 70 MB) - that needs the internet once."))
        busy = ocr.job()
        if busy and busy.pid != pid:
            st.caption(f"Another paper is being read now ({busy.title[:60]}); one at a time.")
        if st.button("📷 Read with OCR", key=f"ocr_go_{pid}", disabled=bool(busy), type="primary"):
            ocr.start(pid)
            st.rerun()


@st.fragment(run_every=1.0)
def _progress(pid):
    j = ocr.job(pid)
    if not j:
        return
    if not j.active:
        st.rerun()                       # finished: redraw the page (the index reloads with the new text)
        return
    label = {"starting": "Starting…", "installing": "Installing text recognition (one time)…",
             "reading": j.message, "indexing": j.message}.get(j.state, j.message)
    eta = j.eta()
    st.progress(j.fraction() if j.state == "reading" else (1.0 if j.state == "indexing" else 0.0),
                text=label + (f" · about {int(eta // 60)} min {int(eta % 60)} s left" if eta else ""))
    if j.state in ("starting", "installing", "reading"):
        if st.button("Cancel", key=f"ocr_cancel_{pid}"):
            j.cancel()
            st.toast("Cancelling - nothing will be changed.")
