"""The app's look: four themes, chosen in ⚙️ Settings and remembered in data/settings.json (see prefs.py).

Each theme sets Streamlit's own theme options (colours, fonts, corner radius - so buttons, inputs, tables and the sidebar
all follow it) plus a few CSS variables for the app's own pieces (top bar, citations, evidence, highlights). Streamlit
re-sends the theme to the browser on every rerun, so a new theme shows straight away without restarting the app.
Only fonts that come with Windows are used: nothing is downloaded, and it works offline."""
import streamlit as st
from streamlit import config as stconfig
import prefs

THEMES = {
    "classic": {
        "label": "Classic",
        "about": "The original look: clean, neutral and blue. Follows Windows light or dark mode.",
        "swatch": ["#FFFFFF", "#31333F", "#2F6FDF", "#F0F2F6"],
        "options": {"theme.primaryColor": "#2f6fdf"},
        "vars": {"accent": "#2f6fdf", "accent2": "#2f6fdf", "line": "rgba(128,128,128,.28)",
                 "rule": "rgba(128,128,128,.28)", "muted": "rgba(128,128,128,1)", "mark": "#ffe08a",
                 "soft": "rgba(47,111,223,.08)", "read": "inherit", "head": "inherit"},
        "css": "",
    },
    "swiss": {
        "label": "Swiss Scientific Editorial",
        "about": "Academic publishing and Swiss graphic design: paper white, ink black, vermilion and cobalt, strong "
                 "type and a serif for reading answers.",
        "swatch": ["#F8F8F5", "#202020", "#E45136", "#345CBA", "#E5E5E0"],
        "options": {
            "theme.base": "light", "theme.primaryColor": "#E45136", "theme.backgroundColor": "#F8F8F5",
            "theme.secondaryBackgroundColor": "#EEEEE8", "theme.textColor": "#202020", "theme.linkColor": "#345CBA",
            "theme.borderColor": "#D6D6CF", "theme.showWidgetBorder": True, "theme.baseRadius": "0.15rem",
            "theme.buttonRadius": "0.15rem",
            "theme.font": "'Helvetica Neue', Helvetica, Arial, sans-serif",
            "theme.headingFont": "'Helvetica Neue', Helvetica, Arial, sans-serif",
            "theme.codeFont": "Consolas, 'Courier New', monospace",
            "theme.codeBackgroundColor": "#EFEFE9",
            "theme.sidebar.backgroundColor": "#F1F1EC", "theme.sidebar.secondaryBackgroundColor": "#E7E7E1",
            "theme.showSidebarBorder": True,
            "theme.dataframeHeaderBackgroundColor": "#E5E5E0", "theme.dataframeBorderColor": "#E5E5E0",
        },
        "vars": {"accent": "#E45136", "accent2": "#345CBA", "line": "#E5E5E0", "rule": "#202020",
                 "muted": "#6B6B66", "mark": "#FBD9CD", "soft": "rgba(228,81,54,.07)",
                 "read": "Georgia, Cambria, 'Times New Roman', serif",
                 "head": "'Helvetica Neue', Helvetica, Arial, sans-serif"},
        "css": """
.ra-top{border-bottom:3px solid var(--ra-rule)}
.ra-top h1{font-weight:800;letter-spacing:-.02em}
h1,h2,h3,h4{font-weight:800 !important;letter-spacing:-.01em}
div[data-testid="stChatMessage"] .stMarkdown p, div[data-testid="stChatMessage"] .stMarkdown li{
  font-family:var(--ra-read);font-size:1.04rem;line-height:1.6}
div[data-testid="stTab"] p{font-weight:700 !important}
.ra-sec{color:var(--ra-accent)}
""",
    },
    "lab": {
        "label": "Modern Computational Lab",
        "about": "Scientific computing: cloud white and deep ink, electric indigo, a dark tool sidebar kept apart "
                 "from your research.",
        "swatch": ["#F7F8FA", "#242B3A", "#5756C8", "#8B79C9", "#5C91B8"],
        "options": {
            "theme.base": "light", "theme.primaryColor": "#5756C8", "theme.backgroundColor": "#F7F8FA",
            "theme.secondaryBackgroundColor": "#ECEFF5", "theme.textColor": "#242B3A", "theme.linkColor": "#5756C8",
            "theme.borderColor": "#DDE2EA", "theme.showWidgetBorder": True, "theme.baseRadius": "0.6rem",
            "theme.buttonRadius": "0.6rem",
            "theme.font": "'Segoe UI Variable Text', 'Segoe UI', system-ui, sans-serif",
            "theme.headingFont": "'Segoe UI Variable Display', 'Segoe UI', system-ui, sans-serif",
            "theme.codeFont": "'Cascadia Code', 'Cascadia Mono', Consolas, monospace",
            "theme.codeBackgroundColor": "#EEF0F6",
            "theme.sidebar.backgroundColor": "#242B3A", "theme.sidebar.secondaryBackgroundColor": "#2F3749",
            "theme.sidebar.textColor": "#E6E9F2", "theme.sidebar.primaryColor": "#8B79C9",
            "theme.sidebar.borderColor": "#3B4458", "theme.sidebar.linkColor": "#B9C3FF",
            "theme.sidebar.codeBackgroundColor": "#2F3749",
            "theme.dataframeHeaderBackgroundColor": "#ECEFF5", "theme.dataframeBorderColor": "#E2E6EC",
        },
        "vars": {"accent": "#5756C8", "accent2": "#5C91B8", "line": "#E2E6EC", "rule": "#E2E6EC",
                 "muted": "#6A7387", "mark": "#E3E1FA", "soft": "rgba(87,86,200,.07)",
                 "read": "inherit", "head": "'Segoe UI Variable Display', 'Segoe UI', system-ui, sans-serif"},
        "css": """
.ra-top{border-bottom:1px solid var(--ra-line)}
.ra-pill{background:#fff}
.ra-pill.ok{border-color:rgba(87,86,200,.35);background:rgba(87,86,200,.06)}
div[data-testid="stVerticalBlockBorderWrapper"]{background:#FFFFFF}
section[data-testid="stSidebar"] .ra-sec{color:#A9A3E6}
""",
    },
    "industrial": {
        "label": "Industrial Architecture",
        "about": "Industrial design and materials: concrete, charcoal and chalk, rust orange and steel blue, square "
                 "corners and a strong navigation bar.",
        "swatch": ["#E6E2D9", "#292B2A", "#F5F3ED", "#B9603F", "#657C8B"],
        "options": {
            "theme.base": "light", "theme.primaryColor": "#B9603F", "theme.backgroundColor": "#F5F3ED",
            "theme.secondaryBackgroundColor": "#E6E2D9", "theme.textColor": "#292B2A", "theme.linkColor": "#657C8B",
            "theme.borderColor": "#C9C4B9", "theme.showWidgetBorder": True, "theme.baseRadius": "0rem",
            "theme.buttonRadius": "0rem",
            "theme.font": "'Segoe UI', system-ui, sans-serif",
            "theme.headingFont": "Bahnschrift, 'DIN Alternate', 'Segoe UI', sans-serif",
            "theme.codeFont": "Consolas, monospace",
            "theme.codeBackgroundColor": "#ECE8E0",
            "theme.sidebar.backgroundColor": "#E6E2D9", "theme.sidebar.secondaryBackgroundColor": "#F5F3ED",
            "theme.sidebar.borderColor": "#AAA69C", "theme.showSidebarBorder": True,
            "theme.dataframeHeaderBackgroundColor": "#E6E2D9", "theme.dataframeBorderColor": "#D6D1C6",
        },
        "vars": {"accent": "#B9603F", "accent2": "#657C8B", "line": "#D6D1C6", "rule": "#292B2A",
                 "muted": "#6F6B63", "mark": "#F2D4C4", "soft": "rgba(185,96,63,.07)",
                 "read": "inherit", "head": "Bahnschrift, 'DIN Alternate', 'Segoe UI', sans-serif"},
        "css": """
.ra-top{border-bottom:4px solid var(--ra-rule)}
.ra-top h1{text-transform:uppercase;letter-spacing:.06em;font-weight:600}
div[data-testid="stTabs"] div[role="tablist"]{background:#292B2A;padding:0 .6rem}
div[data-testid="stTab"] p{color:#F5F3ED !important;text-transform:uppercase;letter-spacing:.04em;
  font-family:var(--ra-head);font-weight:600 !important;font-size:.86rem !important}
div[data-testid="stTab"]{padding:.55rem .62rem !important}
div[data-testid="stTab"][aria-selected="true"] p{color:#E9A07F !important}
div[data-testid="stTab"]:hover p{color:#FFFFFF !important}
h1,h2,h3,h4{text-transform:none}
.ra-sec{color:var(--ra-accent);font-family:var(--ra-head)}
""",
    },
}
DEFAULT = "classic"
OPTION_KEYS = sorted({k for t in THEMES.values() for k in t["options"]})

BASE_CSS = """
:root{@@VARS@@}
mark{background:var(--ra-mark);color:inherit;padding:0 2px;border-radius:3px}
.snip{font-size:0.92rem;line-height:1.45;margin:0 0 .35rem 0;opacity:.92}
.pg{font-size:.8rem;font-weight:600;opacity:.7;margin-right:.4rem}
.bgtag{font-size:.68rem;font-weight:600;letter-spacing:.02em;padding:1px 6px;border-radius:8px;margin-left:3px;
       background:rgba(128,128,128,.18);color:inherit;opacity:.75;white-space:nowrap;vertical-align:1px}
div[data-testid="stCodeBlock"] pre{white-space:pre-wrap}
.unv{text-decoration:underline wavy #e07b00;text-underline-offset:3px;text-decoration-thickness:1.5px;cursor:help}
.unv2{text-decoration:underline dotted #2f6fdf;text-underline-offset:3px;text-decoration-thickness:2px;cursor:help}
.eye{text-decoration:underline dotted #8a8a8a;text-underline-offset:3px;text-decoration-thickness:2px;cursor:help}
.figcap{font-size:.82rem;line-height:1.35;opacity:.85;margin:.2rem 0 .4rem 0}
div[data-testid="stImage"] img{background:#fff}
/* top bar: what this is, and that it stays on this computer */
.ra-top{display:flex;justify-content:space-between;align-items:flex-end;gap:1rem;flex-wrap:wrap;
        padding:0 0 .75rem 0;margin:-.4rem 0 .2rem 0}
.ra-top h1{font-family:var(--ra-head);font-size:1.75rem;line-height:1.15;margin:0;padding:0}
.ra-top .sub{color:var(--ra-muted);font-size:.92rem;margin-top:.2rem}
.ra-pills{display:flex;gap:.45rem;flex-wrap:wrap}
.ra-pill{display:inline-flex;align-items:center;gap:.45rem;font-size:.8rem;padding:.28rem .75rem;
         border:1px solid var(--ra-line);border-radius:999px;white-space:nowrap}
.ra-dot{width:.5rem;height:.5rem;border-radius:50%;background:#2e9d5b;display:inline-block}
.ra-dot.off{background:#c0392b}
/* navigation: tabs wrap onto a second row on narrow windows instead of hiding behind a scroll arrow */
div[data-testid="stTabs"] div[role="tablist"]{flex-wrap:wrap;row-gap:.1rem;overflow:visible !important}
div[data-testid="stTab"] p{font-size:1rem;font-weight:600}
div[data-testid="stTab"]{padding:.5rem .75rem}
/* sidebar Settings button (ui_settings.open_button) */
.ra-navbtn{width:100%;padding:.42rem .75rem;margin:.1rem 0 .2rem;font:inherit;font-weight:600;color:inherit;
  background:transparent;border:1px solid var(--ra-line);border-radius:.5rem;cursor:pointer;text-align:center}
.ra-navbtn:hover{border-color:var(--ra-accent);color:var(--ra-accent)}
/* less empty space above the page */
div[data-testid="stMainBlockContainer"]{padding-top:2.4rem}
div[data-testid="stSidebarUserContent"]{padding-top:.4rem}
/* sidebar section labels */
.ra-sec{font-size:.7rem;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:var(--ra-muted);
        margin:.9rem 0 .15rem 0}
/* answers: citations jump to their source; sources say whether the answer cites them */
a.ra-cite{text-decoration:none;font-weight:650;color:var(--ra-accent) !important;padding:0 .08em;border-radius:3px}
a.ra-cite:hover{background:var(--ra-soft)}
.ra-anchor{position:relative;top:-4.5rem}
.ra-tag{display:inline-block;font-size:.66rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;
        padding:1px 7px;border-radius:6px;margin-right:.45rem;vertical-align:1px}
.ra-tag.cited{background:var(--ra-soft);color:var(--ra-accent);border:1px solid var(--ra-accent)}
.ra-tag.read{color:var(--ra-muted);border:1px solid var(--ra-line)}
.ra-hint{color:var(--ra-muted);font-size:.9rem}
/* hardware summary and theme previews */
.ra-stat{font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;color:var(--ra-muted);font-weight:700}
.ra-val{font-size:1.05rem;font-weight:600;line-height:1.3;margin-top:.15rem}
.ra-swatch{display:flex;height:2.1rem;border-radius:4px;overflow:hidden;border:1px solid rgba(128,128,128,.3);
           margin:.2rem 0 .5rem 0}
.ra-swatch span{flex:1}
.ra-steps{display:flex;gap:.4rem;flex-wrap:wrap;margin:.2rem 0 1rem 0}
.ra-step{font-size:.8rem;padding:.25rem .7rem;border-radius:999px;border:1px solid var(--ra-line);color:var(--ra-muted)}
.ra-step.on{border-color:var(--ra-accent);color:var(--ra-accent);font-weight:700;background:var(--ra-soft)}
.ra-step.done{color:inherit}
"""


def current():
    """The chosen theme (an unknown name in settings.json falls back to Classic)."""
    name = prefs.get("theme")
    return name if name in THEMES else DEFAULT


def _want(name, key):
    return THEMES[name]["options"].get(key)


def sync(name=None):
    """Set Streamlit's theme options for theme `name`. Returns True when something changed - the browser then needs
    one rerun to receive the new theme."""
    name = name or current()
    changed = False
    for key in OPTION_KEYS:
        want = _want(name, key)
        try:
            have = stconfig.get_option(key)
        except Exception:
            continue
        if have != want:
            stconfig.set_option(key, want, "themes.py")
            changed = True
    return changed


def css(name=None):
    t = THEMES[name or current()]
    vars_ = ";".join(f"--ra-{k}:{v}" for k, v in t["vars"].items())
    return "<style>" + BASE_CSS.replace("@@VARS@@", vars_) + t["css"] + "</style>"


def apply():
    """Call once near the top of the app: makes Streamlit use the chosen theme and adds the app's own styles."""
    if sync():
        st.rerun()
    st.markdown(css(), unsafe_allow_html=True)


def choose(name):
    """Save a new theme; the caller reruns the app to show it."""
    if name in THEMES:
        prefs.set("theme", name)
        sync(name)


def cli_args():
    """--theme.* options for `streamlit run`, so the app opens in the chosen theme straight away."""
    out = []
    for key, val in THEMES[current()]["options"].items():
        out.append(f"--{key}={str(val).lower() if isinstance(val, bool) else val}")
    return out


def swatch_html(name):
    return "<div class='ra-swatch'>" + "".join(f"<span style='background:{c}'></span>"
                                               for c in THEMES[name]["swatch"]) + "</div>"
