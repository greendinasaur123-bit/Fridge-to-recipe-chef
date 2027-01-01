"""Fridge-to-Recipe Chef: the Streamlit page.

recipes.py  -> recipe data and matching
detector.py -> ingredient detection
"""

import logging

import streamlit as st

from recipes import INGREDIENT_LABELS, RECIPES, normalise_all, rank_recipes

st.set_page_config(
    page_title="Fridge-to-Recipe Chef",
    page_icon="🥑",
    layout="wide"
)

# Streamlit re-runs this whole file on every click. Session state is what survives.
st.session_state.setdefault("selected", [])      # what the ingredient box shows
st.session_state.setdefault("detections", None)  # None = not scanned yet
st.session_state.setdefault("from_photo", [])    # the items the photo added
st.session_state.setdefault("threshold", 0.10)


def sync_photo_items() -> None:
    """Update the items that came from the photo, keeping hand-picked ones."""
    from detector import best_per_label

    found = [
        d["label"]
        for d in best_per_label(st.session_state.detections, st.session_state.threshold)
    ]
    by_hand = [x for x in st.session_state.selected if x not in st.session_state.from_photo]
    st.session_state.selected = normalise_all(by_hand + found)
    # An item that was already picked by hand stays hand-picked.
    st.session_state.from_photo = [x for x in found if x not in by_hand]


def on_new_photo() -> None:
    """Forget the last photo's results so they are not shown on the new one."""
    old = st.session_state.from_photo
    st.session_state.selected = [x for x in st.session_state.selected if x not in old]
    st.session_state.from_photo = []
    st.session_state.detections = None


def on_edit() -> None:
    """Tidy typed items ("Eggs" -> "egg") and forget photo items the user removed."""
    st.session_state.selected = normalise_all(st.session_state.selected)
    st.session_state.from_photo = [
        x for x in st.session_state.from_photo if x in st.session_state.selected
    ]


def photo_section() -> None:
    """Upload a photo, scan it, and show what was found."""
    st.subheader("📸 Upload your fridge photo")
    uploaded_file = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png", "webp"],
        on_change=on_new_photo
    )
    if not uploaded_file:
        return

    # Imported here because PyTorch is slow to load and the page works without it.
    with st.spinner("Getting ready…"):
        from detector import best_per_label, detect, draw_boxes, open_photo

    try:
        image = open_photo(uploaded_file)
    except Exception:
        logging.exception("Could not open the uploaded photo")
        st.error("This file could not be opened as an image. Please try another photo.")
        return

    if st.button("🔍 Detect ingredients", type="primary", width="stretch"):
        try:
            with st.spinner("Looking for ingredients…"):
                st.session_state.detections = detect(image, INGREDIENT_LABELS)
            sync_photo_items()
        except Exception:
            # Full details go to the server log, not to the user's screen.
            logging.exception("Ingredient detection failed")
            st.error(
                "The image detector could not run. You can still choose your "
                "ingredients by hand, or try again in a minute."
            )

    if st.session_state.detections is None:
        st.image(image, caption="Your fridge photo", width="stretch")
        return

    found = best_per_label(st.session_state.detections, st.session_state.threshold)
    st.image(draw_boxes(image, found), caption="What the model found", width="stretch")
    st.slider(
        "Minimum confidence", 0.05, 0.50, step=0.01, key="threshold", on_change=sync_photo_items,
        help="Lower it to find more items. Raise it if you see wrong ones."
    )
    if found:
        st.success(f"Found {len(found)} possible ingredient(s). Please review them.")
    else:
        st.warning("No ingredients found. Lower the confidence or try a brighter, clearer photo.")


def recipe_section(ingredients: list[str]) -> None:
    """Show matching recipes. They update as soon as the ingredients change."""
    st.subheader("🍽️ Recipes you can make")
    if not ingredients:
        st.info("Add at least one ingredient to see recipes.")
        return

    tags = list(dict.fromkeys(recipe["tag"] for recipe in RECIPES))
    tag = st.selectbox("Meal", tags, index=None, placeholder="Any meal")
    results = rank_recipes(ingredients, tag)
    if not results:
        st.warning("No matching recipes found. Try another meal or add more ingredients.")
        return

    st.caption("Recipes you have the most ingredients for come first.")
    for result in results:
        recipe, matched, missing = result["recipe"], result["matched"], result["missing"]
        if missing:
            status = f"🛒 {len(matched)} of {len(recipe['ingredients'])} ingredients"
        else:
            status = "✅ you have everything"
        with st.expander(f"{recipe['name']} — {status}"):
            st.write(f"**Category:** {recipe['tag']}  |  **Estimated time:** {recipe['time']}")
            st.write("**You have:** " + ", ".join(matched))
            if missing:
                st.write("**You still need:** " + ", ".join(missing))
            st.write("**Instructions**")
            st.markdown("\n".join(f"{n}. {step}" for n, step in enumerate(recipe["instructions"], 1)))


st.title("🥑 Fridge-to-Recipe Chef")
st.write("Upload a photo of your fridge and discover what you can cook with what you already have.")
st.caption(
    "Your photo is analysed by a model running inside this app. "
    "The model is downloaded the first time it runs, so the first scan is slower."
)

left, right = st.columns(2)
with left:
    # Runs before the ingredient box, so a scan can still update the box's value.
    photo_section()
with right:
    st.subheader("🧺 Your ingredients")
    st.multiselect(
        "Available ingredients",
        options=INGREDIENT_LABELS,
        key="selected",
        on_change=on_edit,
        accept_new_options=True,
        placeholder="Choose, or type your own",
        help="English, Roman Urdu and Urdu names work, for example: eggs, aloo, پیاز"
    )
    st.caption("Review the detected items. Remove anything wrong and add what was missed.")

st.divider()
recipe_section(st.session_state.selected)

st.divider()
st.caption("Note: Ingredient detection can make mistakes, especially when items are hidden or packaging covers them. Always check the ingredient list yourself. Follow safe food-storage and cooking practices.")
