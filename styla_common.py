"""Shared Study 2 rules: outfit codes, image folder and the explanation template.
Used by both app.py (conversational group) and purchase.py (purchase-history group)."""
import os
import re

# ── Study 2: show the recommended outfit ─────────────────────────────────────
REC_RE = re.compile(r"\[\[\s*(MIN|ROM|STR)\s*-\s*(NEU|BRI)\s*-\s*(SKT|PNT)\s*\]\]")
BOTTOM_WORDS = {"SKT": "skirts and dresses", "PNT": "trousers"}
STYLE_WORDS  = {"MIN": "minimal and clean", "ROM": "romantic and soft", "STR": "street and casual"}
COLOUR_WORDS = {"NEU": "neutral", "BRI": "bright"}
_APP_DIR = os.path.dirname(os.path.abspath(__file__))
# Images live in ./stimuli; fall back to the app folder if they were uploaded there.
STIMULI_DIR = (
    os.path.join(_APP_DIR, "stimuli")
    if os.path.isdir(os.path.join(_APP_DIR, "stimuli"))
    else _APP_DIR
)


STYLE_REASON = {
    "MIN": "Its clean lines and simple shapes match the minimal and clean style you prefer",
    "ROM": "Its soft fabrics and delicate details match the romantic and soft style you prefer",
    "STR": "Its relaxed, easy-going pieces match the street and casual style you prefer",
}
COLOUR_REASON = {
    "NEU": "the neutral colour palette keeps the look calm and polished",
    "BRI": "the brighter colours add a cheerful, eye-catching touch",
}
BOTTOM_REASON = {"SKT": "a skirt", "PNT": "trousers"}
OCCASION_REASON = {
    "MIN": "comfortable yet put-together",
    "ROM": "gentle and charming",
    "STR": "relaxed and fun",
}


def build_explanation(style: str, colour: str, bottom: str) -> str:
    """Template-based explanation (identical rules for every participant)."""
    bottom_txt = "a dress" if (style, colour, bottom) == ("ROM", "BRI", "SKT") else BOTTOM_REASON[bottom]
    return (
        f"**Why this outfit:** {STYLE_REASON[style]}, and {COLOUR_REASON[colour]}. "
        f"It is built around {bottom_txt}, which you prefer to wear, and it feels "
        f"{OCCASION_REASON[style]} for a first date dinner at a restaurant."
    )
