"""
Study 2 - purchase-history condition.

Participants pick 3-5 items "most similar to clothes I have bought before",
choose skirts/dresses or trousers, and Styla recommends one of the 12 outfits
using fixed rules (most-picked style and colour; ties broken at random).

Run locally:  streamlit run purchase.py --server.port 8502
Passcodes:    PH1 = no explanation, PH2 = with explanation
"""
import os
import random
import time
from collections import Counter

import streamlit as st

from styla_common import STIMULI_DIR, build_explanation

CONDITIONS = {
    "PH1": {"show_explanation": False},
    "PH2": {"show_explanation": True},
}
MIN_ITEMS, MAX_ITEMS = 3, 5

st.set_page_config(page_title="Styla", page_icon="👗", layout="centered")
st.markdown(
    """
    <style>
    div[data-testid="stCheckbox"] label p {font-size: 0.85rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def load_items():
    """Read item_<STYLE>-<COLOUR>_<name>.png files from the stimuli folder."""
    items = []
    for f in sorted(os.listdir(STIMULI_DIR)):
        if not (f.startswith("item_") and f.endswith(".jpg")):
            continue
        code, name = f[len("item_"):-len(".jpg")].split("_", 1)
        style, colour = code.split("-")
        items.append({
            "file": os.path.join(STIMULI_DIR, f),
            "id": f,
            "style": style,
            "colour": colour,
            "label": name.replace("_", " ").capitalize().replace("aline", "A-line"),
        })
    return items


def pick(counter: Counter) -> str:
    """Most frequent category; ties broken at random."""
    top = max(counter.values())
    return random.choice(sorted(k for k, v in counter.items() if v == top))


ss = st.session_state
ss.setdefault("condition", None)
ss.setdefault("result", None)

st.title("Styla")

# ── Passcode gate ─────────────────────────────────────────────────────────────
if ss["condition"] is None:
    st.write("Enter your passcode below to start.")
    code = st.text_input("Passcode", placeholder="Enter your passcode here",
                         label_visibility="collapsed")
    if st.button("Start", type="primary"):
        key = code.strip().upper()
        if key in CONDITIONS:
            ss["condition"] = key
            ss["order"] = random.sample(range(len(load_items())), len(load_items()))
            st.rerun()
        elif not key:
            st.error("Please enter your passcode.")
        else:
            st.error("This passcode is not valid. Please check it and try again.")
    st.stop()

cond = CONDITIONS[ss["condition"]]
items = load_items()

# ── Result page ───────────────────────────────────────────────────────────────
if ss["result"]:
    style, colour, bottom = ss["result"]
    out_code = f"{style}-{colour}-{bottom}"
    st.write("Thank you! Based on your purchase history, here is the outfit I picked "
             "for your first date dinner.")
    st.image(os.path.join(STIMULI_DIR, f"outfit_{out_code}.jpg"), width=420)
    if cond["show_explanation"]:
        st.markdown(build_explanation(style, colour, bottom))
    st.info(f"Your completion code is **{out_code}**. Please write it down, then press the **back arrow (←)** at the top left of your browser to return to the survey.")
    st.stop()

# ── Selection page ────────────────────────────────────────────────────────────
st.write(
    "Hi, I'm Styla, your AI fashion assistant! Imagine you are preparing for a **first date: "
    "a casual dinner at a restaurant**. I'll recommend an outfit for this date based on your "
    "purchase history."
)
st.subheader("1. Your purchase history")
st.write(f"Select **{MIN_ITEMS} to {MAX_ITEMS} items** that are most similar to "
         "clothes you have bought before.")

ordered = [items[i] for i in ss["order"]]
selected = []
for row in range(0, len(ordered), 4):
    cols = st.columns(4)
    for col, item in zip(cols, ordered[row:row + 4]):
        with col:
            st.image(item["file"], width="stretch")
            if st.checkbox(item["label"], key=item["id"]):
                selected.append(item)

st.caption(f"{len(selected)} selected")

st.subheader("2. Filter")
bottom_choice = st.radio(
    "For your first date dinner, show me:",
    ["Skirts & dresses", "Trousers"],
    index=None,
    horizontal=True,
)

if st.button("Get my recommendation", type="primary"):
    if not (MIN_ITEMS <= len(selected) <= MAX_ITEMS):
        st.error(f"Please select between {MIN_ITEMS} and {MAX_ITEMS} items.")
    elif bottom_choice is None:
        st.error("Please choose skirts & dresses or trousers.")
    else:
        with st.spinner("Styla is analysing your purchase history..."):
            time.sleep(2.5)
        style = pick(Counter(i["style"] for i in selected))
        colour = pick(Counter(i["colour"] for i in selected))
        bottom = "SKT" if bottom_choice == "Skirts & dresses" else "PNT"
        ss["result"] = (style, colour, bottom)
        st.rerun()
