"""How Ask finds the passages an answer is built from (also used by tools/bench_retrieval.py).

    question ─► hybrid search (meaning + keywords, rag.Index.search)
             ─► [broad questions only] 2-3 extra search queries written by the local model, results merged (RRF)
             ─► [optional] a local re-ranking model re-orders the best candidates
             ─► one passage per paper first, then second passages from the strongest papers
             ─► wider context (the passages either side)            ─► the answer model

Everything runs on this computer. Each step falls back to the one before it when it's switched off, not
installed, too slow or fails, so a question is always answered. The extra queries are only used to search;
the answer is written from the passages alone.
"""
import re
import time
from pathlib import Path

import requests

import config
import prefs
import rag

# ---------------------------------------------------------------- settings (⚙️ Settings → How your papers are searched)
DEFAULTS = {
    "rerank": True,            # use a re-ranking model when one is downloaded
    "rerank_model": "auto",    # "auto" or the id of one in config.RERANKERS
    "multi_query": True,       # extra search queries for broad questions
    "max_queries": 3,          # extra queries at most (1-3)
    "candidates": 30,          # passages the re-ranker reads at most (10-60)
    "depth": 150,              # best matches of each kind (meaning, keywords) merged for library-wide questions
    "windows": False,          # re-ranker also reads a long passage's end (slower; worse on the benchmark - not in Settings)
}


def settings():
    s = dict(DEFAULTS)
    saved = prefs.load().get("search") or {}
    if isinstance(saved, dict):
        s.update({k: v for k, v in saved.items() if k in DEFAULTS})
    s["max_queries"] = max(1, min(3, int(s["max_queries"])))
    s["candidates"] = max(10, min(60, int(s["candidates"])))
    s["depth"] = max(60, min(400, int(s["depth"])))
    return s


def save(**changes):
    s = settings()
    s.update(changes)
    prefs.set("search", {k: s[k] for k in DEFAULTS})


# ---------------------------------------------------------------- re-ranking model
def reranker_path(r):
    return Path(config.MODELS_DIR) / r["file"]


def installed_rerankers():
    return [r for r in config.RERANKERS if reranker_path(r).exists()
            and reranker_path(r).stat().st_size == r["size"]]


def _gpu_room_mb():
    """Graphics memory left for a re-ranker after the answer model (None: no usable graphics chip)."""
    try:
        import models, services
        g = models.gpu()
        if not g:
            return None
        _, p = services.chat_plan()
        used = (p.get("est") or 0) if p.get("ngl") == "999" else g["total"]    # partly on the CPU: no room
        return g["total"] - used - (1536 if g.get("integrated") else 350)
    except Exception:
        return None


def choose_reranker(s=None):
    """(model, on_gpu) to use, or (None, None). Auto: the best one that runs fast here - BGE on a graphics chip
    with room for it, otherwise the tiny English one on the processor, otherwise BGE on the processor."""
    s = s or settings()
    have = installed_rerankers()
    if not have:
        return None, None
    room = _gpu_room_mb()
    fits = lambda r: room is not None and room >= r["gpu_mb"] > 0
    if s["rerank_model"] != "auto":
        r = next((r for r in have if r["id"] == s["rerank_model"]), None)
        if r:
            return r, fits(r)
    for r in have:
        if fits(r):
            return r, True
    tiny = next((r for r in have if r["gpu_mb"] == 0), None)
    if tiny:
        return tiny, False
    return have[0], False


def rerank_state():
    """What ⚙️ Settings shows: ('ready'|'starting'|'off'|'no-model'|'failed'|'stopped', detail, model, on_gpu)."""
    import services
    s = settings()
    r, gpu = choose_reranker(s)
    if not s["rerank"]:
        return "off", "Switched off.", r, gpu
    if not r:
        return "no-model", "No re-ranking model downloaded yet.", None, None
    st_ = services.rerank_status()
    if st_["state"] in ("ready", "starting", "failed") and st_["file"] == str(reranker_path(r)):
        return st_["state"], st_.get("error", ""), r, gpu
    if services.rerank_up() and st_["file"] is None:          # started by an earlier run of the app
        return "ready", "", r, gpu
    return "stopped", "", r, gpu


def autostart():
    """Start the re-ranking engine in the background when it's switched on and a model is downloaded."""
    import services
    s = settings()
    if not s["rerank"]:
        services.stop_reranker()
        return
    r, gpu = choose_reranker(s)
    if r and (config.ENGINE_DIR / "llama-server.exe").exists():
        services.start_reranker(reranker_path(r), gpu)


WINDOW = 800          # the re-ranker reads a passage in windows of this many characters: its time grows with the text


def _windows(text, both=True):
    """A short passage whole; a longer one as its beginning and its end (the better score counts), so a fact at the
    end of a long passage - often a paragraph that ran on from the page before - isn't cut off."""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= WINDOW + 150 or not both:
        return [text[:WINDOW + 150]]
    return [text[:WINDOW], text[-WINDOW:]]


def rerank(query, hits, papers, timeout=8.0, windows=True):
    """Relevance scores (higher = better) for each hit, from the local re-ranking model; None if it's unavailable."""
    if not hits:
        return []
    docs, owner = [], []
    for i, h in enumerate(hits):
        title = papers.get(h["paper_id"], {}).get("title", "")
        for w in _windows(h.get("core") or h["text"], windows):
            docs.append(f"{title}\n{w}")
            owner.append(i)
    try:
        r = requests.post(f"{config.RERANK_URL}/v1/rerank", timeout=timeout,
                          json={"model": "reranker", "query": query, "documents": docs, "top_n": len(docs)})
        r.raise_for_status()
        out = [None] * len(hits)
        for item in r.json()["results"]:
            i, sc = owner[item["index"]], float(item["relevance_score"])
            out[i] = sc if out[i] is None else max(out[i], sc)
        return None if any(v is None for v in out) else out
    except Exception:
        return None


# ---------------------------------------------------------------- extra search queries for broad questions
# a question about the library as a whole ("…across my papers", "these studies", "the literature") or about a family
# of methods ("what are the main ways…", "compare the approaches…") - not a look-up of one fact, table or figure
_CORPUS = re.compile(r"(?i)\b(?:(?:my|these|the|those|different|various|other) (?:papers|studies|articles|works|"
                     r"literature|library|authors|researchers)|the literature|across (?:my|these|the|different) "
                     r"(?:papers|studies|works|library|literature))\b")
_FAMILY = re.compile(r"(?i)\b(?:compare|comparison of|contrast|(?:main|major|different|various|common|typical|key) "
                     r"(?:ways|methods|approaches|techniques|strategies|models|types|limitations|challenges|findings|"
                     r"trends|families)|what (?:approaches|methods|techniques|strategies) (?:are|have|do|exist)|"
                     r"which (?:[\w-]+ ){0,3}(?:methods|models|approaches|techniques|algorithms)|limitations of|state of the art|overview of|"
                     r"pros and cons)\b")
_LOOKUP = re.compile(r"(?i)\b(?:table|figure|fig\.|how many|how much|what (?:value|number|percentage)|which page)\b")


def is_broad(q, single=False):
    """A question that probably needs several papers and several wordings: 'compare the approaches…', 'what are the
    main ways…', 'limitations across these studies…'. Look-ups (a value, a table, a figure) and questions about one
    paper stay on the normal path."""
    if single or len(q.split()) < 6 or _LOOKUP.search(q):
        return False
    return bool(_CORPUS.search(q) or _FAMILY.search(q))


EXPAND_PROMPT = """You help search a library of research papers. Write {n} different short search queries for the question below, using the technical terms, synonyms and method names that papers on this topic would use. Each query 3-8 words, no full sentences, no facts or numbers that aren't in the question.

Reply with exactly {n} lines, each starting with "Q: ", and nothing else.

Question: {q}"""


def expand_queries(q, n=3, timeout=12.0):
    """[extra queries] written by the local answer model; [] if it fails or is too slow."""
    try:
        cl = rag.client("chat").with_options(timeout=timeout, max_retries=0)
        r = cl.chat.completions.create(
            model=config.CHAT_MODEL, temperature=0.2, max_tokens=60 + 30 * n,
            messages=[{"role": "user", "content": EXPAND_PROMPT.format(n=n, q=q.strip())}],
            extra_body={"chat_template_kwargs": {"enable_thinking": False}})
        text = rag._visible(r.choices[0].message.content or "")
    except Exception:
        return []
    out, seen = [], {q.strip().lower()}
    for line in text.splitlines():
        m = re.match(r"\s*(?:[-*\d.)\s]*)?(Q)\s*[:：]\s*(.+)", line)
        if not m:
            continue
        s = m.group(2).strip().strip('"').strip()
        if 2 <= len(s.split()) <= 14 and s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
    return out[:n]


def fuse(lists, weights=None):
    """Reciprocal-rank fusion of several ranked hit lists into one (best first)."""
    if len(lists) == 1:
        return list(lists[0])
    weights = weights or [1.0] * len(lists)
    score, keep = {}, {}
    for hits, w in zip(lists, weights):
        for rank, h in enumerate(hits):
            cid = h["chunk_id"]
            score[cid] = score.get(cid, 0) + w / (60 + rank)
            keep.setdefault(cid, h)
    order = sorted(score, key=score.get, reverse=True)
    return [dict(keep[c], score=score[c]) for c in order]


ADD_PAPERS = 3        # papers a broad question's rewordings may add


def _per_paper(ranked, cap, limit):
    out, per = [], {}
    for h in ranked:
        if per.get(h["paper_id"], 0) < cap:
            per[h["paper_id"]] = per.get(h["paper_id"], 0) + 1
            out.append(h)
            if len(out) >= limit:
                break
    return out


def select(ranked, k):
    """The library-wide mix Ask uses: the best passage of each paper first (so answers draw on many papers),
    then second passages from the strongest papers. -> (hits, spread)"""
    spread = _per_paper(ranked, 1, 40)
    deep = _per_paper(ranked, 2, 2 * k)
    first = spread[:max(k, 10)]
    seen = {h["chunk_id"] for h in first}
    return first + [h for h in deep if h["chunk_id"] not in seen], spread


# ---------------------------------------------------------------- the whole pipeline
def retrieve(idx, q, k, papers, allowed=None, include_refs=False, use_vectors=True, rq=None, opts=None):
    """Passages for an answer. q: the question; rq: what to search for (q, or q plus the previous question for a
    follow-up). Returns {'hits', 'spread', 'info'}: hits are widened with the passages either side (when
    config.WIDE_CONTEXT); info says what ran and how long it took."""
    s = settings() if opts is None else dict(settings(), **opts)
    rq = rq or q
    single = allowed is not None and len(allowed) == 1
    info = {"queries": [], "reranked": False, "rerank_ms": 0, "expand_ms": 0, "search_ms": 0}
    t0 = time.perf_counter()

    queries = [rq]
    if s["multi_query"] and use_vectors and is_broad(q, single):
        t = time.perf_counter()
        extra = expand_queries(q, s["max_queries"])
        info["expand_ms"] = round((time.perf_counter() - t) * 1000)
        info["queries"] = extra
        queries += extra

    t = time.perf_counter()
    depth = 60 if single else s["depth"]
    search = lambda text, kk, per: idx.search(text, k=kk, allowed=allowed, include_refs=include_refs, per_paper=per,
                                              use_vectors=use_vectors, depth=depth)
    if single:
        pool = max(k, s["candidates"]) if s["rerank"] else k
        ranked = fuse([search(x, pool, pool) for x in queries], [1.0] + [0.5] * (len(queries) - 1))
        hits, spread, n_first = ranked[:k], [], 0
    else:
        lists = [search(x, 160, 4) for x in queries]          # up to 4 passages per paper (re-ranker candidates)
        ranked = lists[0]
        hits, spread = select(ranked, k)                       # exactly the search of 1.5 (with the deeper pool)
        n_first = min(max(k, 10), len(spread))
        if len(lists) > 1:
            # the rewordings only ADD papers the question itself didn't bring in: their best passage goes in right
            # after the question's own papers, before the second passages of the strongest ones
            have = {h["paper_id"] for h in hits}
            found = fuse(lists[1:])
            add = _per_paper([h for h in found if h["paper_id"] not in have], 1, ADD_PAPERS)
            info["added_papers"] = len(add)
            hits = hits[:n_first] + add + hits[n_first:]
            n_first += len(add)
            ranked = ranked + [h for h in found if h["chunk_id"] not in {x["chunk_id"] for x in ranked}]
    info["search_ms"] = round((time.perf_counter() - t) * 1000)

    # re-ranking: reads the chosen passages plus other passages of the same papers, then for each paper keeps its
    # best passage and orders everything by relevance. The set of papers doesn't change (search chose it), so
    # broad questions keep their spread, and a look-up gets the passage that actually answers it.
    if s["rerank"] and len(q.split()) >= 4 and len(hits) >= 3 and rerank_state()[0] == "ready":
        papers_in = {h["paper_id"] for h in hits}
        if single:
            cands = ranked[:max(len(hits), s["candidates"])]
        else:
            # each chosen paper's best passage, then round-robin its 2nd, 3rd, 4th passages (in search order), so
            # the re-ranker can find the passage that answers the question in any of the papers
            firsts = _per_paper(hits, 1, len(hits))
            cands, seen = list(firsts), {h["chunk_id"] for h in firsts}
            by_paper = {}
            for h in ranked:
                if h["chunk_id"] not in seen and h["paper_id"] in papers_in:
                    by_paper.setdefault(h["paper_id"], []).append(h)
            for rnd in range(3):
                for f in firsts:
                    more = by_paper.get(f["paper_id"], [])
                    if rnd < len(more) and len(cands) < s["candidates"]:
                        cands.append(more[rnd])
        t = time.perf_counter()
        scores = rerank(q, cands, papers, windows=bool(s["windows"]))
        info["rerank_ms"] = round((time.perf_counter() - t) * 1000)
        if scores:
            info["reranked"] = True
            for h, sc in zip(cands, scores):
                h["rerank"] = sc
            by = sorted(cands, key=lambda h: h["rerank"], reverse=True)
            if single:
                hits = by[:k]
            else:
                firsts = _per_paper(by, 1, len(papers_in))               # each paper's best passage, best first
                head = [h for h in firsts if h["paper_id"] in {x["paper_id"] for x in hits[:n_first]}]
                tail_papers = [h for h in firsts if h not in head]
                used = {h["chunk_id"] for h in head}
                rest = _per_paper([h for h in by if h["chunk_id"] not in used], 1, len(hits))   # 2nd passage per paper
                hits = (head + tail_papers + rest)[:len(hits)]
    if config.WIDE_CONTEXT:
        hits = rag.expand_hits(hits, wide=None if single else 3)
    info["total_ms"] = round((time.perf_counter() - t0) * 1000)
    return {"hits": hits, "spread": spread, "info": info}
