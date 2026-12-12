"""Retrieval benchmark: does search put the right papers and pages in front of the answer model?

    python tools/bench_retrieval.py [questions.json] [--db data/index.db] [--variants baseline,multi,rerank,both]

questions.json (keep it in data/, it describes your own library):
  [{"id": "s1", "cat": "single"|"table"|"multi"|"span", "q": "...", "papers": [paper ids],
    "pages": {"<paper id>": [PDF page numbers]}}]          # pages: single-paper and span questions
  span: a paragraph or table split across pages - one passage must cover all the listed pages

Scores, per variant, on what the answer model would actually read (after the context budget):
  single/table  - rank of the first passage from the right paper covering the right page: hit@1, hit@3, MRR
  multi         - share of the expected papers that reach the answer, and that are in the first 10 passages
Needs the app's AI engine running (search model; answer model for extra queries; re-ranker for re-ranking).
"""
import argparse, json, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import config, rag, retrieval  # noqa: E402

VARIANTS = {"baseline": {"multi_query": False, "rerank": False, "depth": 60},       # = search up to 1.5
            "deep": {"multi_query": False, "rerank": False},
            "multi": {"multi_query": True, "rerank": False},
            "rerank": {"multi_query": False, "rerank": True},
            "both": {"multi_query": True, "rerank": True},
            "both-1window": {"multi_query": True, "rerank": True, "windows": False}}


def legacy(idx, q, k, include_refs=False):
    """The search Ask used up to 1.5 (to check the new pipeline reproduces it with everything switched off)."""
    spread = idx.search(q, k=40, per_paper=1, include_refs=include_refs)
    deep = idx.search(q, k=2 * k, per_paper=2, include_refs=include_refs)
    first = spread[:max(k, 10)]
    seen = {h["chunk_id"] for h in first}
    return [h["chunk_id"] for h in first + [h for h in deep if h["chunk_id"] not in seen]]


def score(item, ctx):
    want = set(item["papers"])
    if item["cat"] == "span":       # page continuity: one passage must itself cover all the expected pages
        need = {int(p): set(v) for p, v in item["pages"].items()}
        for r, h in enumerate(ctx, 1):
            a, b = h.get("span") or (h["page"], h["page"])
            if h["paper_id"] in need and need[h["paper_id"]] <= set(range(a, b + 1)):
                return {"rank": r, "rr": 1 / r, "hit1": r == 1, "hit3": r <= 3, "found": True}
        return {"rank": None, "rr": 0.0, "hit1": False, "hit3": False, "found": False}
    if item["cat"] in ("single", "table"):
        pages = {int(p): set(v) for p, v in item.get("pages", {}).items()}
        for r, h in enumerate(ctx, 1):
            a, b = h.get("pages") or (h["page"], h["page"])
            if h["paper_id"] in want and (not pages.get(h["paper_id"]) or pages[h["paper_id"]] & set(range(a, b + 1))):
                return {"rank": r, "rr": 1 / r, "hit1": r == 1, "hit3": r <= 3, "found": True}
        return {"rank": None, "rr": 0.0, "hit1": False, "hit3": False, "found": False}
    got = [h["paper_id"] for h in ctx]
    return {"recall": len(want & set(got)) / len(want), "recall10": len(want & set(got[:10])) / len(want),
            "papers": len(set(got))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("questions", nargs="?", default=str(config.DATA_DIR / "bench" / "questions.json"))
    ap.add_argument("--db", default=str(config.DB_PATH))
    ap.add_argument("--variants", default="baseline,deep,multi,rerank,both")
    ap.add_argument("--k", type=int, default=6)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    import services
    if not services._up(config.EMBED_PORT):
        sys.exit("The app's AI engine isn't running (search model on port %d): start the app first." % config.EMBED_PORT)
    if not services._up(config.CHAT_PORT):
        print("Note: the answer model isn't running, so no extra queries can be written.")
    items = json.loads(Path(a.questions).read_text("utf-8"))
    idx = rag.Index(a.db)
    papers = idx.papers
    budget = config.CONTEXT_LENGTH - config.MAX_ANSWER_TOKENS - 300
    print(f"{len(items)} questions · {len(idx):,} passages in {a.db}")

    same = sum(legacy(idx, it["q"], a.k) == [h["chunk_id"] for h in retrieval.select(
        retrieval.fuse([idx.search(it["q"], k=120, per_paper=2, depth=60)]), a.k)[0]] for it in items if it["cat"] == "multi")
    print(f"switched-off pipeline = old search on {same}/{sum(it['cat'] == 'multi' for it in items)} library-wide questions")

    report = {"db": a.db, "when": time.strftime("%Y-%m-%d %H:%M"), "variants": {}}
    for name in a.variants.split(","):
        opts = VARIANTS[name]
        rows = []
        for it in items:
            allowed = None
            res = retrieval.retrieve(idx, it["q"], a.k, papers, opts=opts)
            ctx = rag.fit_hits(res["hits"], papers, 0, budget)
            rows.append({"id": it["id"], "cat": it["cat"], **score(it, ctx), **res["info"], "n_ctx": len(ctx)})
        single = [r for r in rows if r["cat"] in ("single", "table")]
        multi = [r for r in rows if r["cat"] == "multi"]
        span = [r for r in rows if r["cat"] == "span"]
        summ = {
            "single_hit1": sum(r["hit1"] for r in single) / len(single), "single_hit3": sum(r["hit3"] for r in single) / len(single),
            "single_mrr": statistics.mean(r["rr"] for r in single), "single_found": sum(r["found"] for r in single) / len(single),
            "multi_recall": statistics.mean(r["recall"] for r in multi), "multi_recall10": statistics.mean(r["recall10"] for r in multi),
            "ms_median": statistics.median(r["total_ms"] for r in rows), "ms_max": max(r["total_ms"] for r in rows),
            "rerank_ms_median": statistics.median([r["rerank_ms"] for r in rows if r["reranked"]] or [0]),
            "expand_ms_median": statistics.median([r["expand_ms"] for r in rows if r["queries"]] or [0]),
            "reranked": sum(r["reranked"] for r in rows), "expanded": sum(bool(r["queries"]) for r in rows),
            "span_found": sum(r["found"] for r in span) / len(span) if span else None,
        }
        report["variants"][name] = {"summary": summ, "rows": rows}
        print(f"\n== {name}: single hit@1 {summ['single_hit1']:.0%} · hit@3 {summ['single_hit3']:.0%} · MRR "
              f"{summ['single_mrr']:.2f} · in context {summ['single_found']:.0%} | multi recall {summ['multi_recall']:.0%}"
              f" (top 10: {summ['multi_recall10']:.0%}) | search {summ['ms_median']} ms median, {summ['ms_max']} max"
              f" | re-ranked {summ['reranked']} ({summ['rerank_ms_median']} ms) · expanded {summ['expanded']}"
              f" ({summ['expand_ms_median']} ms)" + (f" | cross-page passage found {summ['span_found']:.0%}" if span else ""))
        for r in rows:
            extra = f"rank {r['rank']}" if r["cat"] != "multi" else f"recall {r['recall']:.0%} / top10 {r['recall10']:.0%}"
            print(f"   {r['id']:4} {extra:28} {r['total_ms']:5} ms" + (f"  +{len(r['queries'])} queries" if r["queries"] else ""))
    out = Path(a.out or config.DATA_DIR / "bench" / f"results-{time.strftime('%Y%m%d-%H%M')}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1, default=str), "utf-8")
    print(f"\nSaved {out}")


if __name__ == "__main__":
    main()
