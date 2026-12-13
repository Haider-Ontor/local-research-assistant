"""Optional text recognition (OCR) for scanned PDFs - on this computer, with RapidOCR.

Some PDFs are pictures of pages: they have no selectable text, so search can't see inside them. The indexer flags
those (`check`), the Library offers "Read with OCR", and a background job recognises the text page by page (with
progress and Cancel). The recognised text is kept in data/ocr/<file sha1>.json, so re-reading the library later
reuses it; then only that paper's passages are rebuilt (indexer.rechunk). The PDF itself is never changed, and the
paper's old passages stay until the new ones are stored, so a failure or a cancel changes nothing.

RapidOCR (Apache-2.0, ~30 MB with its models, offline) isn't part of the normal install: the first "Read with OCR"
installs it into the app's Python (`install`). Its models ship inside the package - nothing else is downloaded.
"""
import importlib.util
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import config

OCR_DIR = Path(config.DATA_DIR) / "ocr"
PACKAGE = "rapidocr"


# ---------------------------------------------------------------- spotting scanned pages
def _page_words(page):
    return len(page.get_text("text").split())


def _image_share(page):
    """Share of the page area covered by images (0-1)."""
    area = abs(page.rect) or 1
    covered = 0.0
    try:
        for info in page.get_image_info():
            r = page.rect & info["bbox"]
            covered += abs(r) if not r.is_empty else 0
    except Exception:
        return 0.0
    return min(1.0, covered / area)


def check(doc):
    """{'pages', 'words', 'scanned': [page numbers], 'suggest': bool, 'why': str} for an open PDF.
    A page counts as scanned when it has almost no text (< OCR_PAGE_WORDS) but a picture covers most of it; a short
    paper with real text is never flagged. OCR is suggested when the whole paper has < OCR_MIN_WORDS words, or when
    at least OCR_SCANNED_SHARE of its pages (and at least 2) look scanned."""
    n, words, scanned = len(doc), 0, []
    for i, page in enumerate(doc):
        w = _page_words(page)
        words += w
        if w < config.OCR_PAGE_WORDS and _image_share(page) >= 0.4:
            scanned.append(i + 1)
    # little text in all AND pictures of pages: a scan (a short PDF with real text and no page pictures isn't)
    whole = words < config.OCR_MIN_WORDS and n > 0 and len(scanned) >= max(1, n // 2)
    part = len(scanned) >= max(2, round(config.OCR_SCANNED_SHARE * n))
    why = ("it has almost no selectable text - it's probably a scan" if whole else
           f"{len(scanned)} of its {n} pages are pictures of text" if part else "")
    return {"pages": n, "words": words, "scanned": scanned if not whole else list(range(1, n + 1)),
            "suggest": bool(whole or part), "why": why}


# ---------------------------------------------------------------- recognised text, kept per file
def cache_path(sha1):
    return OCR_DIR / f"{sha1}.json"


def load(sha1):
    """{page number: text} recognised earlier for this exact file, or None."""
    try:
        d = json.loads(cache_path(sha1).read_text("utf-8"))
        return {int(k): v for k, v in d["pages"].items()}
    except Exception:
        return None


def _save(sha1, pages, seconds):
    OCR_DIR.mkdir(parents=True, exist_ok=True)
    tmp = cache_path(sha1).with_suffix(".tmp")
    tmp.write_text(json.dumps({"engine": PACKAGE, "when": time.time(), "seconds": round(seconds),
                               "pages": {str(k): v for k, v in pages.items()}}, ensure_ascii=False), "utf-8")
    os.replace(tmp, cache_path(sha1))


# ---------------------------------------------------------------- the OCR engine
def available():
    return importlib.util.find_spec(PACKAGE) is not None


def _uv():
    for p in (Path(config.APP_DIR) / "tools" / "uv").rglob("uv.exe"):
        return str(p)
    return None


def install(log=print):
    """Install RapidOCR into the app's own Python (one time, ~30 MB plus OpenCV). True when it worked."""
    py = sys.executable
    uv = _uv()
    cmd = [uv, "pip", "install", "--python", py, PACKAGE] if uv else [py, "-m", "pip", "install", PACKAGE]
    log("Installing text recognition (RapidOCR)…")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception as e:
        log(f"Couldn't install it: {e}")
        return False
    if r.returncode != 0:
        log("Couldn't install it: " + (r.stderr or r.stdout).strip()[-600:])
        return False
    importlib.invalidate_caches()
    return available()


_ENGINE = None


def engine():
    global _ENGINE
    if _ENGINE is None:
        import logging
        from rapidocr import RapidOCR
        logging.getLogger("RapidOCR").setLevel(logging.WARNING)
        _ENGINE = RapidOCR()
    return _ENGINE


def _lines(boxes, txts, width):
    """Recognised snippets in reading order: two columns read left then right, lines top to bottom."""
    items = []
    for b, t in zip(boxes, txts):
        xs, ys = [p[0] for p in b], [p[1] for p in b]
        items.append((min(xs), max(xs), min(ys), max(ys), t))
    if not items:
        return ""
    mid = width / 2
    narrow = [i for i in items if i[1] - i[0] < 0.55 * width]
    left = [i for i in narrow if i[1] <= mid + 0.03 * width]
    right = [i for i in narrow if i[0] >= mid - 0.03 * width]
    two_cols = len(left) >= 5 and len(right) >= 5 and len(left) + len(right) >= 0.7 * len(items)
    if two_cols:
        full = [i for i in items if i not in left and i not in right]       # titles, wide figures
        groups = [sorted(full + left, key=lambda i: (i[2], i[0])), sorted(right, key=lambda i: (i[2], i[0]))]
    else:
        groups = [items]
    out = []
    for g in groups:
        g = sorted(g, key=lambda i: ((i[2] + i[3]) / 2, i[0]))
        line, last_y, last_h = [], None, 0
        for x0, x1, y0, y1, t in g:
            cy, h = (y0 + y1) / 2, y1 - y0
            if last_y is not None and abs(cy - last_y) > 0.6 * max(h, last_h):
                out.append(" ".join(s for _, s in sorted(line)))
                line = []
            line.append((x0, t))
            last_y, last_h = cy, h
        if line:
            out.append(" ".join(s for _, s in sorted(line)))
        out.append("")
    return "\n".join(out).strip()


def recognise(page, dpi=None):
    """The text of one PDF page, recognised from its picture."""
    import numpy as np
    pix = page.get_pixmap(dpi=dpi or config.OCR_DPI)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3].copy()
    r = engine()(img)
    if r is None or not getattr(r, "txts", None):
        return ""
    keep = [(b, t) for b, t, s in zip(r.boxes, r.txts, r.scores) if s >= 0.5 and t.strip()]
    return _lines([b for b, _ in keep], [t for _, t in keep], pix.w)


# ---------------------------------------------------------------- the background job (one at a time)
class Job:
    def __init__(self, pid, title):
        self.pid, self.title = pid, title
        self.state = "starting"          # starting, installing, reading, indexing, done, failed, cancelled
        self.done_pages, self.total_pages, self.message, self.started = 0, 0, "", time.time()
        self._cancel = threading.Event()

    @property
    def active(self):
        return self.state in ("starting", "installing", "reading", "indexing")

    def cancel(self):
        self._cancel.set()

    def fraction(self):
        return self.done_pages / self.total_pages if self.total_pages else 0.0

    def eta(self):
        if not self.done_pages or self.state != "reading":
            return None
        per = (time.time() - self.started) / self.done_pages
        return per * (self.total_pages - self.done_pages)


_JOBS = {}
_LOCK = threading.Lock()


def job(pid=None):
    """The job for a paper, or the running one."""
    if pid is not None:
        return _JOBS.get(pid)
    return next((j for j in _JOBS.values() if j.active), None)


def start(pid):
    """Start reading one paper with OCR in the background. Returns its Job (or the one already running)."""
    import indexer
    with _LOCK:
        running = job()
        if running:
            return running
        con = indexer.connect()
        row = con.execute("SELECT path, sha1, meta FROM papers WHERE id=?", (pid,)).fetchone()
        con.close()
        title = json.loads(row[2] or "{}").get("title", "") if row else ""
        j = _JOBS[pid] = Job(pid, title)
    threading.Thread(target=_run, args=(j, row), daemon=True).start()
    return j


def _run(j, row):
    import pymupdf
    import indexer
    try:
        if not row:
            raise RuntimeError("the paper isn't in the library any more")
        path, sha1, _ = row
        if not available():
            j.state = "installing"
            if not install(lambda m: setattr(j, "message", m)):
                raise RuntimeError(j.message or "couldn't install text recognition")
        if j._cancel.is_set():
            j.state = "cancelled"
            return
        j.state, j.message = "reading", "Loading the text recognition model…"
        t0 = time.time()
        with pymupdf.open(path) as doc:
            info = check(doc)
            pages = info["scanned"] or list(range(1, len(doc) + 1))
            j.total_pages, j.started = len(pages), time.time()
            engine()
            found = {}
            for n, pno in enumerate(pages, 1):
                if j._cancel.is_set():
                    j.state, j.message = "cancelled", "Cancelled - nothing was changed."
                    return
                j.message = f"Reading page {pno} ({n} of {len(pages)})…"
                found[pno] = recognise(doc[pno - 1])
                j.done_pages = n
        words = sum(len(t.split()) for t in found.values())
        if words < 20:
            raise RuntimeError("no text was recognised on these pages (they may be pictures or drawings)")
        _save(sha1, found, time.time() - t0)
        j.state, j.message = "indexing", "Adding the text to the search index…"
        con = indexer.connect()
        try:
            n = indexer.rechunk(con, indexer.client(), j.pid, path, j.title)
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()
        j.state = "done"
        j.message = f"Done: {words:,} words recognised on {len(found)} pages, {n} passages added to search."
    except Exception as e:
        j.state, j.message = "failed", f"OCR didn't work: {e}. The paper is unchanged."
