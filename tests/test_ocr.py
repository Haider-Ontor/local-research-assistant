"""Scanned-PDF detection and how recognised text becomes passages (no OCR engine needed).
Run: .venv\\Scripts\\python.exe -m pytest tests   (or: python tests\\test_ocr.py)"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pymupdf  # noqa: E402
import indexer, ocr  # noqa: E402


def _text_page(doc, text):
    p = doc.new_page()
    p.insert_textbox(pymupdf.Rect(40, 60, 550, 800), text, fontsize=10)


def _scan_page(doc, text):
    src = pymupdf.open()
    _text_page(src, text)
    pix = src[0].get_pixmap(dpi=100)
    doc.new_page().insert_image(pymupdf.Rect(0, 0, 595, 842), pixmap=pix)


def test_text_paper_is_not_flagged():
    d = pymupdf.open()
    for _ in range(5):
        _text_page(d, "Normal selectable text in a research paper. " * 60)
    assert not ocr.check(d)["suggest"]


def test_short_text_paper_is_not_flagged():
    d = pymupdf.open()
    _text_page(d, "An erratum: the value in Table 2 should read 4.2 GHz.")
    assert not ocr.check(d)["suggest"]


def test_fully_scanned_paper_is_flagged():
    d = pymupdf.open()
    for _ in range(3):
        _scan_page(d, "Scanned words on a page. " * 80)
    c = ocr.check(d)
    assert c["suggest"] and c["scanned"] == [1, 2, 3] and "scan" in c["why"]


def test_partly_scanned_paper_is_flagged_with_its_pages():
    d = pymupdf.open()
    for _ in range(4):
        _scan_page(d, "Scanned words on a page. " * 80)
    for _ in range(6):
        _text_page(d, "Normal selectable text in this paper. " * 60)
    c = ocr.check(d)
    assert c["suggest"] and c["scanned"] == [1, 2, 3, 4]


def test_one_figure_page_is_not_enough():
    d = pymupdf.open()
    _scan_page(d, "A full-page figure. " * 40)
    for _ in range(9):
        _text_page(d, "Normal selectable text in this paper. " * 60)
    assert not ocr.check(d)["suggest"]


def test_recognised_pages_replace_only_those_pages():
    d = pymupdf.open()
    _scan_page(d, "x " * 50)
    for _ in range(2):
        _text_page(d, "Normal selectable text in this paper. " * 60)
    pieces = indexer.extract_pieces(d, {1: "Recognised text from the scanned first page. " * 40})
    assert {p[0] for p in pieces} == {1, 2, 3}
    assert any("Recognised text" in t for a, _, _, t in pieces if a == 1)
    assert not any("Recognised text" in t for a, _, _, t in pieces if a != 1)


def test_reading_order_two_columns():
    W = 1000
    boxes = [[(50, y), (450, y), (450, y + 20), (50, y + 20)] for y in range(100, 300, 30)] + \
            [[(550, y), (950, y), (950, y + 20), (550, y + 20)] for y in range(100, 300, 30)]
    txts = [f"L{i}" for i in range(7)] + [f"R{i}" for i in range(7)]
    out = ocr._lines(boxes, txts, W).split()
    assert out.index("L6") < out.index("R0")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
