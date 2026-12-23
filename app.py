import streamlit as st
from PIL import Image
from transformers import pipeline
import torch

st.set_page_config(
    page_title="Fridge-to-Recipe Chef",
    page_icon="🥑",
    layout="wide"
)

st.title("🥑 Fridge-to-Recipe Chef")
st.write("Upload a photo of your fridge and discover what you can cook with what you already have.")

st.info(
    "Your photo is analysed with a pretrained vision model running in this app. "
    "No paid AI API key is required. The model is downloaded the first time it runs."
)

# A practical starter list. Object detection is limited to these candidate labels.
INGREDIENT_LABELS = [
    "apple", "banana", "orange", "lemon", "tomato", "potato", "onion",
    "carrot", "cucumber", "bell pepper", "broccoli", "spinach", "lettuce",
    "cabbage", "mushroom", "corn", "peas", "avocado", "garlic",
    "egg", "milk", "cheese", "yogurt", "butter", "bread",
    "chicken", "fish", "sausage", "beef", "rice", "pasta"
]

@st.cache_resource(show_spinner="Loading the image-recognition model…")
def load_detector():
    # CPU is used so the app can run without a GPU.
    device = -1
    return pipeline(
        task="zero-shot-object-detection",
        model="google/owlvit-base-patch32",
        device=device
    )

RECIPES = [
    {
        "name": "Cheesy Vegetable Omelette",
        "ingredients": ["egg", "cheese", "tomato", "onion", "spinach", "bell pepper"],
        "instructions": [
            "Chop the vegetables into small pieces.",
            "Beat the eggs in a bowl and season with salt and pepper.",
            "Cook the onion and vegetables in a lightly oiled pan.",
            "Pour in the eggs, add cheese and cook until set.",
            "Fold the omelette and serve warm."
        ],
        "time": "15 minutes",
        "tag": "Breakfast"
    },
    {
        "name": "Tomato Garlic Pasta",
        "ingredients": ["pasta", "tomato", "garlic", "onion", "cheese"],
        "instructions": [
            "Boil the pasta according to its packet instructions.",
            "Cook chopped onion and garlic in a pan.",
            "Add chopped tomatoes and simmer until they soften.",
            "Mix in the cooked pasta and a little pasta water.",
            "Top with cheese and serve."
        ],
        "time": "25 minutes",
        "tag": "Lunch / Dinner"
    },
    {
        "name": "Chicken and Vegetable Stir-Fry",
        "ingredients": ["chicken", "carrot", "broccoli", "bell pepper", "onion", "garlic"],
        "instructions": [
            "Cut the chicken and vegetables into bite-sized pieces.",
            "Cook the chicken thoroughly in a hot pan.",
            "Add onion, garlic and the other vegetables.",
            "Stir-fry until the vegetables are tender but still slightly crisp.",
            "Season to taste and serve with rice if available."
        ],
        "time": "25 minutes",
        "tag": "Lunch / Dinner"
    },
    {
        "name": "Potato and Egg Breakfast",
        "ingredients": ["potato", "egg", "onion", "tomato"],
        "instructions": [
            "Dice the potatoes and cook them in a pan until golden and tender.",
            "Add chopped onion and tomato.",
            "Make space in the pan and add the eggs.",
            "Cook until the eggs are done to your preference.",
            "Season and serve."
        ],
        "time": "20 minutes",
        "tag": "Breakfast"
    },
    {
        "name": "Fresh Garden Salad",
        "ingredients": ["lettuce", "cucumber", "tomato", "carrot", "avocado"],
        "instructions": [
            "Wash all vegetables thoroughly.",
            "Chop the lettuce, cucumber and tomato.",
            "Grate the carrot and slice the avocado.",
            "Combine everything in a bowl.",
            "Add your favourite dressing and toss gently."
        ],
        "time": "10 minutes",
        "tag": "Light meal"
    },
    {
        "name": "Creamy Banana Yogurt Bowl",
        "ingredients": ["banana", "yogurt", "apple"],
        "instructions": [
            "Add yogurt to a serving bowl.",
            "Slice the banana and apple.",
            "Arrange the fruit over the yogurt.",
            "Add nuts or honey if you have them.",
            "Serve immediately."
        ],
        "time": "5 minutes",
        "tag": "Snack"
    },
    {
        "name": "Cheesy Garlic Toast",
        "ingredients": ["bread", "cheese", "garlic", "butter"],
        "instructions": [
            "Mix softened butter with finely chopped garlic.",
            "Spread the mixture over the bread.",
            "Add grated or sliced cheese.",
            "Toast in a pan or oven until crisp and melted.",
            "Serve warm."
        ],
        "time": "10 minutes",
        "tag": "Snack"
    },
    {
        "name": "Simple Vegetable Fried Rice",
        "ingredients": ["rice", "egg", "carrot", "peas", "onion"],
        "instructions": [
            "Use cooked, cooled rice if available.",
            "Cook chopped onion, carrot and peas in a pan.",
            "Add the egg and scramble it.",
            "Stir in the rice and mix thoroughly.",
            "Season to taste and heat until piping hot."
        ],
        "time": "15 minutes",
        "tag": "Lunch / Dinner"
    }
]

if "detected_ingredients" not in st.session_state:
    st.session_state.detected_ingredients = []

left, right = st.columns([1, 1])

with left:
    st.subheader("📸 Upload your fridge photo")
    uploaded_file = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png", "webp"]
    )
    if uploaded_file:
        image = Image.open(uploaded_file).convert("RGB")
        st.image(image, caption="Your fridge photo", use_container_width=True)
        if st.button("🔍 Detect ingredients", type="primary", use_container_width=True):
            try:
                detector = load_detector()
                results = detector(image, candidate_labels=INGREDIENT_LABELS)
                found = []
                for item in results:
                    label = item["label"].lower()
                    if item["score"] >= 0.10 and label not in found:
                        found.append(label)
                st.session_state.detected_ingredients = found
                if not found:
                    st.warning("I couldn't confidently detect any supported ingredients. Try a brighter, clearer photo.")
                else:
                    st.success(f"Found {len(found)} possible ingredient(s). Please review them.")
            except Exception as error:
                st.error("The image detector could not start. Check the deployment logs for details.")
                st.code(str(error))

with right:
    st.subheader("🧺 Your ingredients")
    st.caption("Review the detected items and add or remove ingredients before finding recipes.")
    selected = st.multiselect(
        "Available ingredients",
        options=INGREDIENT_LABELS,
        default=[x for x in st.session_state.detected_ingredients if x in INGREDIENT_LABELS]
    )
    extra = st.text_input("Add another ingredient (optional)", placeholder="e.g. coriander")
    if st.button("➕ Add ingredient") and extra.strip():
        if extra.strip().lower() not in selected:
            selected.append(extra.strip().lower())
        st.session_state.manual_extra = extra.strip().lower()
        st.rerun()

    if selected:
        st.write("**Selected:** " + ", ".join(selected))
    else:
        st.write("No ingredients selected yet. Upload a photo or choose ingredients above.")

st.divider()
st.subheader("🍽️ Recipes you can make")

if st.button("Find my recipes", type="primary", use_container_width=True):
    ingredients = set(x.lower() for x in selected)
    if "manual_extra" in st.session_state:
        ingredients.add(st.session_state.manual_extra)
    if not ingredients:
        st.warning("Please upload a fridge photo or select at least one ingredient.")
    else:
        ranked = []
        for recipe in RECIPES:
            matched = sorted(ingredients.intersection(recipe["ingredients"]))
            if matched:
                ranked.append((len(matched), recipe, matched))
        ranked.sort(key=lambda x: x[0], reverse=True)
        st.session_state.recipe_results = ranked

if "recipe_results" in st.session_state:
    results = st.session_state.recipe_results
    if not results:
        st.warning("No matching starter recipes found. Try adding more ingredients.")
    else:
        st.caption("Recipes are ranked by how many of your selected ingredients they use.")
        for score, recipe, matched in results:
            with st.expander(f"{recipe['name']} — {score} matching ingredient(s)"):
                st.write(f"**Category:** {recipe['tag']}  |  **Estimated time:** {recipe['time']}")
                st.write("**Ingredients from your fridge:** " + ", ".join(matched))
                missing = [x for x in recipe["ingredients"] if x not in ingredients]
                if missing:
                    st.write("**You may also need:** " + ", ".join(missing))
                st.write("**Instructions**")
                for step_number, step in enumerate(recipe["instructions"], start=1):
                    st.write(f"{step_number}. {step}")

st.divider()
st.caption("Note: Ingredient detection can make mistakes, especially when items are hidden or packaging covers them. Always check the ingredient list yourself. Follow safe food-storage and cooking practices.")
