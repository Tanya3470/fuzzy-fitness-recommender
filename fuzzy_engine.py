"""Mamdani fuzzy inference engine for fitness recommendations (pure Python)."""

def trap(x, a, b, c, d):
    """Trapezoidal membership function (a<=b<=c<=d). Triangle when b==c."""
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return (x - a) / (b - a) if b != a else 1.0
    return (d - x) / (d - c) if d != c else 1.0

# ---- Linguistic variables: name -> {term: (a, b, c, d)} -------------------
VARIABLES = {
    "sleep": {  # hours per night
        "range": (0, 12), "unit": "hours",
        "terms": {"poor": (0, 0, 4.5, 6), "okay": (5, 6.5, 7.5, 8.5), "good": (7.5, 8.5, 12, 12)},
    },
    "steps": {  # steps per day
        "range": (0, 20000), "unit": "steps",
        "terms": {"low": (0, 0, 2000, 5000), "medium": (3000, 6000, 9000, 12000), "high": (9000, 13000, 20000, 20000)},
    },
    "activity": {  # self-rated activity level 0-10
        "range": (0, 10), "unit": "/10",
        "terms": {"low": (0, 0, 2, 4), "moderate": (3, 4.5, 6, 7.5), "high": (6.5, 8, 10, 10)},
    },
    "intensity": {  # output: recommended workout intensity 0-100
        "range": (0, 100), "unit": "%",
        "terms": {"rest": (0, 0, 10, 25), "light": (15, 30, 40, 55),
                  "moderate": (45, 55, 65, 75), "intense": (65, 80, 100, 100)},
    },
}

# ---- Rule base: 3x3x3 = 27 rules (IF sleep AND steps AND activity THEN intensity)
LEVELS = {"sleep": ["poor", "okay", "good"], "steps": ["low", "medium", "high"],
          "activity": ["low", "moderate", "high"]}
OUTPUT_BY_SCORE = ["rest", "light", "light", "moderate", "moderate", "intense", "intense"]

def build_rules():
    rules = []
    for si, s in enumerate(LEVELS["sleep"]):
        for ti, t in enumerate(LEVELS["steps"]):
            for ai, a in enumerate(LEVELS["activity"]):
                out = OUTPUT_BY_SCORE[si + ti + ai]
                if s == "poor" and out in ("moderate", "intense"):
                    out = "light"          # safety: poor sleep caps intensity
                rules.append({"sleep": s, "steps": t, "activity": a, "then": out})
    return rules

RULES = build_rules()

def fuzzify(name, x):
    return {t: trap(x, *p) for t, p in VARIABLES[name]["terms"].items()}

def label_for(score):
    if score < 25: return "Rest & recovery"
    if score < 50: return "Light activity"
    if score < 75: return "Moderate workout"
    return "Intense workout"

ADVICE = {
    "Rest & recovery": "Prioritise rest today: gentle stretching, hydration and an earlier bedtime.",
    "Light activity": "Go for a relaxed walk, yoga or mobility work for 20-30 minutes.",
    "Moderate workout": "A steady jog, cycling or a bodyweight circuit for 30-45 minutes suits you.",
    "Intense workout": "You are well rested and active: try HIIT, strength training or a long run.",
}

def recommend(sleep, steps, activity):
    inputs = {"sleep": float(sleep), "steps": float(steps), "activity": float(activity)}
    for k, v in inputs.items():
        lo, hi = VARIABLES[k]["range"]
        if not lo <= v <= hi:
            raise ValueError(f"{k} must be between {lo} and {hi}")
    mu = {k: fuzzify(k, v) for k, v in inputs.items()}

    # Rule evaluation: AND = min
    fired, clipped = [], {t: 0.0 for t in VARIABLES["intensity"]["terms"]}
    for r in RULES:
        w = min(mu["sleep"][r["sleep"]], mu["steps"][r["steps"]], mu["activity"][r["activity"]])
        if w > 0:
            fired.append({"if": f"sleep={r['sleep']}, steps={r['steps']}, activity={r['activity']}",
                          "then": r["then"], "strength": round(w, 3)})
            clipped[r["then"]] = max(clipped[r["then"]], w)   # aggregation = max

    # Defuzzification: centroid over 0..100
    num = den = 0.0
    agg = []
    for x in range(0, 101):
        m = max(min(w, trap(x, *VARIABLES["intensity"]["terms"][t])) for t, w in clipped.items())
        agg.append(round(m, 4))
        num += x * m; den += m
    score = num / den if den else 0.0
    label = label_for(score)
    fired.sort(key=lambda r: -r["strength"])
    return {"score": round(score, 1), "label": label, "advice": ADVICE[label],
            "memberships": {k: {t: round(v, 3) for t, v in d.items()} for k, d in mu.items()},
            "fired_rules": fired, "aggregated": agg}
