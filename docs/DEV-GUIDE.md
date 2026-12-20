# Developer guide

## Every new terminal
    cd /mnt/DA6E520E6E51E433/projects_s/resolve
    source .venv/bin/activate

The virtual environment is the standard `.venv` folder in the project (ignored by git). Leave it with `deactivate`. In VS Code, run Python: Select Interpreter and pick `./.venv/bin/python` so new terminals activate it on their own.

If `python3 -m venv .venv` fails with a permission or symlink error, the project drive does not support virtual environments. Check with `findmnt -no FSTYPE -T .` (Windows-style types such as ntfs, fuseblk, exfat or vfat can fail) and create the environment on a Linux drive instead, for example `python3 -m venv ~/.venv-resolve`.

## Git
One-time setup in this repo:

    git config core.fileMode false
    git config user.name "Your real name"
    git config user.email "your private GitHub noreply address"

Everyday:

    git status
    git add -A
    git commit -m "What changed"
    git push                      # if asked for a password, use your personal access token
    git log --oneline -5

The repository is `Shimu-I/resolve`, branch `master`, pushed over HTTPS.

## Applying update patches
Commit your own changes first, then:

    scripts/update.sh 0019        # apply, re-author to your name, test, push

By hand:

    git am ~/Downloads/<patch-file>
    git am --abort                # only if it reports a conflict

Do not apply a patch twice. `git log --oneline` shows what is already in.

## Deploying the new React app and API (free)
The page and the API are hosted separately, so the page always loads instantly and only the API can sleep.

**Part A: the API on Render (Docker)**
1. Sign up at render.com with GitHub. Sources disagree on whether a card is needed for Docker web services, so check at sign-up.
2. New, Web Service, pick `Shimu-I/resolve`, branch `master`. Language: Docker. Instance type: Free.
3. Environment variables: `ALLOWED_ORIGINS` = `https://shimu-i.github.io` (the site address only, no path). Optionally `ADMIN_TOKEN` = a long random string.
4. Deploy, then open `https://<your-service>.onrender.com/api/health`. It should show `"status":"ok"`.

**Part B: the page on GitHub Pages** (free GitHub Pages needs a public repository)
1. Repository Settings, Pages, Source: **GitHub Actions**.
2. Settings, Secrets and variables, Actions, Variables tab, New variable: `API_URL` = the Render address, no trailing slash.
3. Actions tab, workflow **pages**, Run workflow. The page appears at `https://shimu-i.github.io/resolve/`.

**What to expect:** Render's free service sleeps after 15 minutes without traffic and takes about a minute to wake. The page wakes it as soon as it loads and shows a notice. Some people ping `/api/health` every 14 minutes from a free uptime service to keep it awake; Render does not officially support this and can change its rules. Traces are stored in a temporary file, so they reset when the service restarts.

**Streamlit dashboard:** stays on Streamlit Community Cloud, with its own separate trace file, so it does not show the Render API's traces yet.

For generated answers, add `LLM_PROVIDER`, `GROQ_API_KEY` and `GROQ_MODEL` as secrets in the host's settings, never as files in the repo.

## Branch protection
To block bad merges, add a ruleset on `master` that requires the `gate` and `web` checks. After that, changes go through pull requests.
