"""Subject presets: what the AI pays attention to in your field (⚙️ Settings → Your research).

Every prompt (answers, Explain, study guides, notes, figure explanations) is one shared template. The evidence rules
are the same for every preset - answer only from the excerpts, cite every claim, never invent numbers or references,
keep evidence apart from general knowledge, say when the papers don't cover something. A preset only fills in the
field-specific words (what "exact details" are, what a method looks like, what background knowledge is) and, for
the non-default presets, adds a few lines on what matters in that field.

Engineering & Physical Sciences is the default and reproduces the prompts of 1.6 exactly (tests check this), so
nothing changes for existing users until they pick another preset.
"""
import prefs

DEFAULT = "engineering"

# «SLOTS» in the prompt templates (rag.py, figures.py) -> the words for each field
PRESETS = {
    "engineering": {
        "label": "Engineering & Physical Sciences",
        "about": "Methods and setups, equations and units, measurement conditions, numerical results, uncertainty.",
        "WHO": "an engineering researcher",
        "EXACT": "numbers, units, frequencies, materials, sample sizes and methods",
        "ATTRIB": "method, device, material or study",
        "ATTRIB_EG": '(e.g. "ref. 11 reported ...", "the tetrapolar method is limited to ...")',
        "MEANS": "define every technical term, symbol and unit you use; explain any equation term by term; give "
                 "intuition (a simple physical picture or analogy) where it helps",
        "HOW": "samples, setup, instruments, frequency range, conditions, analysis",
        "BACKGROUND": "background physics",
        "BACKGROUND_SHORT": "physics",
        "NO_CONTEXT": "relate findings to engineering research in general",
        "UNIT_EG": "(e.g. a conductivity in S/m is not eps''; a median is not a mean)",
        "NOTE_METHOD": "samples, setup, instruments, conditions",
        "NOTE_EG": '(e.g. "conductivity 0.45e-2 to 1.6e-2 S/m")',
        "FIG_MEANS": "explain the physics or intuition behind the result",
        "FOCUS": "",
    },
    "biomedical": {
        "label": "Biomedical & Life Sciences",
        "about": "Study design and populations, clinical or lab context, mechanisms, validation, strength of evidence.",
        "WHO": "a biomedical or life-sciences researcher",
        "EXACT": "numbers, units, doses, concentrations, sample sizes, populations, statistical results and methods",
        "ATTRIB": "method, assay, cohort, model organism or study",
        "ATTRIB_EG": '(e.g. "ref. 11 reported ...", "in mice, ...")',
        "MEANS": "define every technical term, abbreviation and unit you use; explain the biological mechanism or the "
                 "logic of the test step by step; give intuition (a simple picture or analogy) where it helps",
        "HOW": "study design, participants or samples (species, cell lines, cohorts), assays and instruments, "
               "conditions, controls, statistical analysis",
        "BACKGROUND": "background biology and medicine",
        "BACKGROUND_SHORT": "biology",
        "NO_CONTEXT": "relate findings to biomedical research in general",
        "UNIT_EG": "(e.g. a concentration in mg/L is not one in mmol/L; a median is not a mean; an odds ratio is not "
                   "a risk ratio)",
        "NOTE_METHOD": "design, participants or samples, assays, conditions, statistics",
        "NOTE_EG": '(e.g. "sensitivity 92% (95% CI 85-96%) in 120 patients")',
        "FIG_MEANS": "explain the biology or intuition behind the result",
        "FOCUS": (
            "\nIn this field, also:\n"
            "- Say what kind of evidence it is (in vitro, animal, observational, randomised trial, review) and the "
            "study population, as the excerpts give them.\n"
            "- Keep statistics exact (n, p-values, confidence intervals, effect sizes); never call a result "
            "significant unless the excerpt does.\n"
            "- Don't turn an association into a cause, and don't give medical advice."),
    },
    "social": {
        "label": "Social Sciences & Humanities",
        "about": "Research questions, theoretical frameworks, qualitative and quantitative methods, context, arguments.",
        "WHO": "a researcher in the social sciences or humanities",
        "EXACT": "numbers, dates, names, sample sizes, quotations, key terms and methods",
        "ATTRIB": "author, source, case, method or study",
        "ATTRIB_EG": '(e.g. "ref. 11 argues ...", "as Weber put it ...")',
        "MEANS": "define every specialist term and concept you use; explain the theory, framework or argument step by "
                 "step; give a concrete example where it helps",
        "HOW": "research question, design, sources or participants, data collection (interviews, surveys, archives, "
               "texts), methods of analysis (qualitative or quantitative), context",
        "BACKGROUND": "background theory and context",
        "BACKGROUND_SHORT": "background",
        "NO_CONTEXT": "relate findings to research in the social sciences and humanities in general",
        "UNIT_EG": "(e.g. a share of respondents is not a share of the population; a median is not a mean)",
        "NOTE_METHOD": "research question, design, sources or participants, data, analysis",
        "NOTE_EG": '(e.g. "38% of the 412 respondents")',
        "FIG_MEANS": "explain the idea or context behind it",
        "FOCUS": (
            "\nIn this field, also:\n"
            "- Name the theoretical framework or school of thought a paper works in, where the excerpts say so.\n"
            "- Keep an author's argument apart from the evidence they give for it, and quote key terms exactly.\n"
            "- Keep findings tied to their setting (place, period, group); don't generalise beyond it."),
    },
    "general": {
        "label": "General research",
        "about": "Neutral, for libraries that mix fields.",
        "WHO": "a researcher",
        "EXACT": "numbers, units, names, dates, sample sizes and methods",
        "ATTRIB": "method, source, material or study",
        "ATTRIB_EG": '(e.g. "ref. 11 reported ...")',
        "MEANS": "define every technical term, symbol and unit you use; explain any equation or argument step by step; "
                 "give intuition (a simple picture or analogy) where it helps",
        "HOW": "data, materials or participants, setup or design, conditions, analysis",
        "BACKGROUND": "background knowledge",
        "BACKGROUND_SHORT": "background",
        "NO_CONTEXT": "relate findings to research in general",
        "UNIT_EG": "(e.g. a value in one unit is not the same quantity in another; a median is not a mean)",
        "NOTE_METHOD": "data, materials or participants, setup, conditions",
        "NOTE_EG": '(e.g. "accuracy 94.2% on 1,200 test samples")',
        "FIG_MEANS": "explain the intuition behind the result",
        "FOCUS": "\nThe papers may come from different fields: use each paper's own terms, and don't assume "
                 "they share methods or definitions.",
    },
}
SLOTS = [k for k in PRESETS[DEFAULT] if k.isupper()]


def current():
    key = prefs.get("preset") or DEFAULT
    return key if key in PRESETS else DEFAULT


def choose(key):
    if key in PRESETS:
        prefs.set("preset", key)


def fill(template, key=None):
    """The template with every «SLOT» filled in for the preset (the current one by default)."""
    p = PRESETS[key or current()]
    for k in SLOTS:
        template = template.replace(f"«{k}»", p[k])
    return template
