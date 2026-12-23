# Fridge-to-Recipe Chef 🥑

A beginner-friendly Streamlit app that detects possible ingredients in a fridge photo and suggests recipes.

## No API key
The app uses Google's pretrained OwlViT model through the Transformers library. It runs inference locally in the Streamlit app process; it does not call a paid AI API. Model files are downloaded on first launch.

## Run locally
1. Install Python 3.10–3.12.
2. Open a terminal in this folder.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   streamlit run app.py
   ```

## Deploy on Streamlit Community Cloud
1. Upload `app.py`, `requirements.txt`, and `README.md` to a GitHub repository.
2. In Streamlit Community Cloud, create a new app.
3. Select your repository, branch, and `app.py`.
4. Deploy.

## Notes
- The first launch can take longer because the model must download.
- Image detection uses CPU and can be slow on free hosting.
- The model only checks the candidate ingredient labels listed in `app.py`.
- Detection is not guaranteed. Review the detected ingredients before using recipe suggestions.
