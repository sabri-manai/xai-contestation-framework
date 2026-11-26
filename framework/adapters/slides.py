"""The slide adapter: the five explanation slides of the XAI-FUNGI think-aloud study.

The slides are fixed images, so the only evidence the system owns is what is on them. FACTS records that, read off
ORIGINAL_VISUALIZATIONS_EN.pdf and re-checked against the images on 25 Nov 2026 (two corrections: the edible
anchor has 8 conditions, not 9; a large cap diameter pushes towards edible in the beeswarm, not towards poisonous).
A claim about what a slide shows is checked against these facts by the decision model; a claim about how the model
behaves would need the classifier, which the corpus does not include, and a claim from mushroom knowledge needs
knowledge the system does not hold. Both are left open.
"""
from __future__ import annotations

from ..api import jev_decide

FACTS: dict[str, dict] = {
    "Descriptive statistics": {
        "caption": "Textual summary of the three numeric features and the missing-data count and percent per column; bar charts of value counts per categorical feature; histograms and box plots of the numeric features.",
        "rows in the data": 61069, "species": 173, "part of the data is simulated": True,
        "cap diameter (cm): mean, median, min, max": [6.73, 5.86, 0.38, 62.34],
        "stem height (cm): mean, min, max": [6.58, 0.0, 33.92], "stem width (mm): mean, max": [12.15, 103.91],
        "percent missing: veil type, spore print colour, veil colour, stem root, stem surface, gill spacing, cap surface, gill attachment, ring type": [94.8, 89.6, 87.9, 86.1, 62.4, 41.0, 30.4, 16.2, 4.0],
        "columns with no missing values include": ["habitat", "cap colour", "season", "stem colour", "gill colour"],
        "more poisonous than edible mushrooms in the data": True, "most common cap shape": "convex", "most common cap colour": "brown",
        "most common gill colour": "white", "units are stated in the column names (cm, mm)": True, "missing values are drawn as a grey bar": True,
        "the class label is misspelled 'edibile' in the first chart": True,
    },
    "SHAP": {
        "caption": "Beeswarm: impact of individual features on the edibility prediction; points to the right (> 0) push towards poisonous, to the left towards edible. Waterfall: contribution of each feature for one mushroom that is actually poisonous.",
        "beeswarm, three features with visible impact (in order)": ["stem_height_cm", "cap_diameter_cm", "stem_width_mm"],
        "beeswarm rows shown": 20, "beeswarm rows with impact near zero": 17, "beeswarm has a legend and a labelled axis": True,
        "a tall stem pushes towards poisonous": True, "a large cap diameter pushes towards poisonous": False,
        "cap colour is among the three features with visible impact": False, "one feature name appears twice in the beeswarm (gills attachment decurrent)": True,
        "waterfall f(x)": 9.959, "waterfall baseline E[f(X)]": 9.208, "waterfall contributions: stem height, stem width, cap diameter": [0.78, -0.22, 0.18],
        "waterfall: other features collapsed into one row": 106, "the unit of f(x) is stated": False,
        "the feature values printed beside the waterfall (1.535, 0.52, 0.55) are in cm or mm": False, "the waterfall mushroom is actually poisonous": True,
    },
    "LIME": {
        "caption": "LIME bars: feature conditions that increase (red, right) or decrease (blue, left) the probability of non-edible/poisonous for one mushroom.",
        "largest red bar": "stem_width_mm <= 5.20 (0.07)", "largest blue bar": "stem_width_mm > 16.56 (-0.07)",
        "no bruising or bleeding pushes towards poisonous": True, "bruising or bleeding pushes towards poisonous": False,
        "white gills push towards edible": True, "a brown stem pushes towards poisonous": True, "stem height above 7.74 cm pushes towards poisonous": True,
        "number of bars": 14, "the mushroom being explained is shown": False, "a stem-height condition is labelled in mm instead of cm": True,
        "'edible' is misspelled 'eadible'": True, "several ranges of the same feature are listed as separate bars": True, "a colour legend is given": False,
    },
    "Counterfactual": {
        "caption": "Counterfactual analysis: what would have to change for a mushroom the model correctly classified as non-edible/poisonous to be predicted edible.",
        "the mushroom is actually poisonous and the model classified it correctly": True, "number of comparisons shown": 2, "the two comparisons are identical": True,
        "the only changed feature": "stem_height_cm, from 1.43 to 23.5", "cap colour or habitat is changed": False,
        "the title says the AI fills in missing data, which is not what the table shows": True,
        "the mushroom: cap diameter, cap colour, habitat, season": [9.41, "yellow", "forests", "autumn"], "fields with no data for this mushroom": 6,
    },
    "Anchor": {
        "caption": "Anchor: a set of feature conditions whose joint presence determines the classification; below, the percentage of cases in which the model predicts the class when the highlighted conditions hold.",
        "edible anchor: conditions, precision": [8, 97.2], "edible anchor with 5 conditions highlighted: precision": 76.2,
        "poisonous anchor: conditions, precision": [5, 97.5], "poisonous anchor with 2 conditions highlighted: precision": 84.0,
        "the anchors contain 'no data' conditions": True, "the text says the anchor need not be a real example": True,
        "typos: 'capCdiameter', 'Eadible'": True, "edible example: cap shape, habitat, season": ["convex", "meadows", "spring"],
        "poisonous example: cap colour, gill attachment": ["green", "adnexed"], "a green cap is one of the poisonous anchor's conditions": True,
    },
}
KINDS = {
    "shown": "The participant says that something the slide itself shows or states is wrong, missing, mislabelled, inconsistent or misleading (a number, a label, a unit, a legend, a title, a typo): a point that looking at the slide can settle.",
    "model": "The participant disputes how the model decides or would decide (which features should matter, what a feature should do, whether a change would flip the prediction): settling it needs the model.",
    "outside": "The participant disputes the content from their own knowledge of mushrooms, from experience, or from doubt about the data or the model that the slide cannot settle.",
    "request": "The participant asks for the explanation to be explained or shown differently, or says they cannot read or understand it, without disputing what it says.",
    "none": "The participant reads, describes, agrees, wonders aloud or talks about something else; nothing is disputed and nothing is asked.",
}
CHECK = {
    "settled": {"type": "noul", "instructions": "Do the listed facts about the slide settle the participant's point, one way or the other?",
                "criteria": {"true": "One or more of the facts directly confirm or directly contradict what the participant says about the slide.",
                             "false": "None of the facts bears directly on the participant's point."}},
    "right": {"type": "noul", "instructions": "Going only by the listed facts about the slide, is the participant right about what the slide shows or fails to show?",
              "criteria": {"true": "The facts confirm the participant's point.", "false": "The facts contradict the participant's point, or do not bear on it."}},
}


class SlideAdapter:
    def __init__(self, fmt: str):
        self.fmt, self.facts = fmt, FACTS[fmt]
        self.context = f"Slide: {fmt}. {self.facts['caption']}"

    def menu(self) -> dict:
        return dict(KINDS)

    def fact_lines(self) -> list[str]:
        return [f"{k}: {v}" for k, v in self.facts.items() if k != "caption"]

    def verify(self, kind: str, text: str) -> tuple[str, str]:
        if kind == "model":
            return "unverifiable", "Checking this needs the classifier itself, which is not available here."
        if kind == "outside":
            return "unverifiable", "This rests on knowledge the system does not hold."
        a = jev_decide({"task": "A study participant comments on an explanation slide. Check the comment against the facts recorded for the slide.",
                        "slide": self.context, "facts": self.fact_lines(), "participant": text}, CHECK, cache_kind="v1_slide_check")["answers"]
        if float(a["settled"]["noul"]) < 0.5:
            return "unverifiable", "Nothing recorded for this slide settles the point."
        return ("supported" if float(a["right"]["noul"]) >= 0.5 else "refuted"), "Checked against what the slide shows."
