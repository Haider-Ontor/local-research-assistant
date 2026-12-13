"""Subject presets keep the evidence rules and leave the default (Engineering) exactly as in 1.6.
Run: .venv\\Scripts\\python.exe -m pytest tests   (or just: python tests\\test_presets.py)"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import figures, presets, rag  # noqa: E402

V16 = json.loads((Path(__file__).parent / "fixtures" / "prompts_v1_6.json").read_text("utf-8"))
TEMPLATES = {"SYSTEM": rag.SYSTEM, "SYSTEM_EXPLAIN": rag.SYSTEM_EXPLAIN, "GUIDE_PROMPT": rag.GUIDE_PROMPT,
             "NOTES_PROMPT": rag.NOTES_PROMPT, "FIG_PROMPT": figures.FIG_PROMPT}
CORE = ["After every factual statement, cite the excerpt number(s)", "Never work out numbers yourself",
        "Never invent facts, numbers or references", "If the excerpts do not contain the answer, say so plainly",
        "When excerpts disagree", "Don't stretch", "never as \"excerpt [3]\" alone"]
CORE_EXPLAIN = ["Every fact from the papers MUST carry its excerpt number", "Never invent numbers, results or references",
                "Never present general knowledge as if a paper said it", "If the excerpts don't answer the question"]


def test_default_is_engineering_and_unchanged():
    assert presets.DEFAULT == "engineering"
    for name, tpl in TEMPLATES.items():
        assert presets.fill(tpl, "engineering") == V16[name], name


def test_every_preset_keeps_the_evidence_rules():
    for key in presets.PRESETS:
        answer, explain = presets.fill(rag.SYSTEM, key), presets.fill(rag.SYSTEM_EXPLAIN, key)
        assert all(c in answer for c in CORE), key
        assert all(c in explain for c in CORE_EXPLAIN), key


def test_every_slot_is_filled():
    for key in presets.PRESETS:
        assert set(presets.SLOTS) <= set(presets.PRESETS[key]), key
        for tpl in TEMPLATES.values():
            assert "«" not in presets.fill(tpl, key), key


def test_unknown_saved_preset_falls_back_to_default(monkeypatch=None):
    import prefs
    old = prefs.get
    prefs.get = lambda k: "no-such-preset" if k == "preset" else old(k)
    try:
        assert presets.current() == "engineering"
    finally:
        prefs.get = old


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
