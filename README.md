# Resolve
Document-grounded customer support assistant with tracing and regression gating. Project records live in `docs/`.

## Python environment
First time only (the venv lives outside the project drive):

    python3 -m venv ~/.venvs/resolve
    source ~/.venvs/resolve/bin/activate
    pip install -r requirements.txt pytest

Every new terminal:

    cd /mnt/DA6E520E6E51E433/projects_s/resolve
    source ~/.venvs/resolve/bin/activate

Leave the environment with `deactivate`.

## Customer app (React)
Needs Node 22 or newer.

    cd web && npm install            # once, and after package changes
    npm run build                    # creates web/dist
    cd .. && uvicorn resolve.api:app # open http://127.0.0.1:8000

While editing the page, run `uvicorn resolve.api:app --reload` in one terminal and `cd web && npm run dev` in another, then open the address Vite prints. `npm test` runs the page tests.
The Streamlit app (`streamlit run app.py`) is now the internal engineering dashboard.

## Run and test
    uvicorn resolve.api:app --reload   # API at http://127.0.0.1:8000/api/docs
    pip install -r requirements-dev.txt  # test tools, once
    streamlit run app.py          # stop with Ctrl+C
    python -m pytest -q
    python eval/run_eval.py

## Git
One-time setup in this repo:

    git config core.fileMode false
    git config user.name "Your real name"
    git config user.email "your real email"

Everyday:

    git status
    git add -A
    git commit -m "What changed"
    git log --oneline -5

Apply an update patch, test it and push in one step (commit your own changes first):

    scripts/update.sh 0005

Or by hand:

    git am ~/Downloads/<patch-file>
    git am --abort                # only if it reports a conflict

## Push to GitHub
Create an empty repo named `resolve` on GitHub (no README), then:

    git remote -v                 # see whether origin already exists
    git remote add origin https://github.com/YOUR_USERNAME/resolve.git
    git push -u origin master

If `origin` exists, use `git remote set-url origin <url>` instead of `add`.
GitHub asks for a personal access token, not your password, over HTTPS.
After later commits run `git push`. To block bad merges, protect `master` and require the `gate` check.

## Deploy free (Streamlit Community Cloud)
Sign in at share.streamlit.io with GitHub, create an app from the repo, main file `app.py`.
It runs in offline mode with no keys. For generated answers add secrets
`LLM_PROVIDER="groq"`, `GROQ_API_KEY`, `GROQ_MODEL`. Check Groq's current free limits first.
Never commit keys.
