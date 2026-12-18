# Haven

An AI-powered emotional support companion prototype for college students. It combines a custom GoEmotions multi-label classifier with conversational AI across three continuous modes:

- **Listen:** Acknowledges feelings without rushing into advice.
- **Reflect:** Asks gentle, open-ended questions to help explore thoughts.
- **Suggest:** Offers 2–3 practical, manageable next steps.

> **Prototype disclaimer:** Haven is a software prototype, not a validated mental-health support product or a replacement for professional care. Emotion predictions are rough contextual signals, not clinical assessments.

## Project structure

```text
app/
  app.py             # Mobile-friendly Streamlit frontend
  chatbot.py         # UI-agnostic HavenChatbot engine (reusable by a mobile API)
  emotion_model.py   # Lazy-loading GoEmotions classifier wrapper
  llm_provider.py    # Google Gemini provider + offline Mock fallback
  prompts.py         # Welcome message, mode prompts, emotion context builder
  safety.py          # Prototype rule-based safety check
notebooks/           # Exploration, preprocessing, training, and evaluation
models/              # Trained emotion_classifier.pkl (git-ignored)
test_files/          # Basic integration test scripts
.streamlit/          # Streamlit theme & server config
```

## Setup

1. Activate the virtual environment and install dependencies:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Configure Google Gemini (optional — Haven runs in offline mock mode until you add a key):

   ```powershell
   Copy-Item .env.example .env
   ```

   Open `.env` and replace `your_gemini_api_key_here` with your key from Google AI Studio:

   ```env
   GEMINI_API_KEY=your_actual_key
   GEMINI_MODEL=gemini-3.5-flash-lite
   LLM_PROVIDER=auto
   ```

   Never commit `.env` to git (it is already listed in `.gitignore`).

3. Run the app:

   ```powershell
   streamlit run app/app.py
   ```

## Deploy publicly (Streamlit Community Cloud)

1. Push your latest commits to `https://github.com/tanusriks18/Haven` (make sure `.env` is **not** committed — only `models/emotion_classifier.pkl` and code files).
2. Sign in at https://share.streamlit.io/ with your GitHub account.
3. Click **Create app** → select repository `tanusriks18/Haven`, branch `main`, and main file path `app/app.py`.
4. Open **Advanced settings**:
   - Choose **Python 3.13** (or **3.12**).
   - Paste your secrets (replace with your real key):

     ```toml
     GEMINI_API_KEY = "your_actual_key"
     GEMINI_MODEL = "gemini-3.5-flash-lite"
     LLM_PROVIDER = "auto"
     ```
5. Click **Deploy!** You'll get a public HTTPS URL that works on both desktop and mobile browsers (users can tap **Add to Home Screen** on their phones).

## Mobile support

- **Now (mobile web):** The Streamlit UI uses a responsive centered layout, collapsed sidebar by default, and touch-friendly mode buttons. To test on your phone over the same Wi-Fi, run:

  ```powershell
  streamlit run app/app.py --server.address 0.0.0.0
  ```

  and open the Network URL shown in the terminal on your phone's browser (or deploy it to Streamlit Community Cloud for an HTTPS link you can "Add to Home Screen").

- **Later (native mobile app):** `HavenChatbot` in `app/chatbot.py` has zero Streamlit dependencies and returns plain JSON-serializable dicts (`response`, `emotions`, `mode`, `safety_triggered`, `provider`). When you're ready for Flutter / React Native / Android / iOS, wrap `HavenChatbot` in a small FastAPI/Starlette REST endpoint (`/chat`) and call it from your mobile client.

## Running test scripts

Run from the project root:

```powershell
python -m test_files.test_prompts
python -m test_files.test_safety
python -m test_files.test_emotion_model
python -m test_files.test_llm_provider
python -m test_files.test_chatbot
```
