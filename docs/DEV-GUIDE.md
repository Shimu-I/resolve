# Developer guide

## Every new terminal
    cd /mnt/DA6E520E6E51E433/projects_s/resolve
    source ~/.venvs/resolve/bin/activate

The virtual environment lives in the home directory because the project drive can break venvs. Leave it with `deactivate`.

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

## Deploying
- **Today:** Streamlit Community Cloud (share.streamlit.io), repository `Shimu-I/resolve`, branch `master`, main file `app.py`. It sleeps after idle time and loses traces on restart.
- **Not set up yet:** hosting for the React page and API. Free hosts sleep when idle, so the page wakes the API on load and shows a notice. Check the chosen host's current free limits first.
- For generated answers, add `LLM_PROVIDER`, `GROQ_API_KEY` and `GROQ_MODEL` as secrets, never as files in the repo.

## Branch protection
To block bad merges, add a ruleset on `master` that requires the `gate` and `web` checks. After that, changes go through pull requests.
