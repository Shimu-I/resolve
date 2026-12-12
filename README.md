# Resolve
Document-grounded customer support assistant with tracing and regression gating. Project records live in `docs/`.

## Run
    pip install -r requirements.txt pytest
    streamlit run app.py
    python -m pytest -q && python eval/run_eval.py

## Push to GitHub
Create an empty repo named `resolve`, then in this folder:

    git remote add origin https://github.com/YOUR_USERNAME/resolve.git
    git push -u origin main

To block bad merges, protect `main` and require the `gate` check.

## Deploy free (Streamlit Community Cloud)
Sign in at share.streamlit.io with GitHub, create an app from the repo, main file `app.py`.
It runs in offline mode with no keys. For generated answers add secrets
`LLM_PROVIDER="groq"`, `GROQ_API_KEY`, `GROQ_MODEL`. Check Groq's current free limits first.
Never commit keys.
