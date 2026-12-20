# How to Set Up and Run FuzzyHeart

Setup guide for Group 4 (SCSE3103). Written for Windows. Mac/Linux notes are included where the commands differ.

## 1. Install Python (one time)

1. Go to https://www.python.org/downloads/
2. Pick **Python 3.14** from the version list (3.13 no longer has installers; 3.12 also works).
3. On the release page, scroll to the **Files** table and download **Windows installer (64-bit)**.
   Do not download the "source tarball" files, the 32-bit/ARM64 installers, or the "Python install manager".
4. Run the installer. On the first screen tick **"Add python.exe to PATH"**, then click **Install Now**.
5. Open a **new** terminal and check: `python --version` (should show 3.14.x).

## 2. Get the project

Clone the team repository:

```
git clone https://github.com/ezmirharris-netizen/COGCOM-CVD-FUZZY-PROJECT.git
cd COGCOM-CVD-FUZZY-PROJECT
```

Then go into the folder that contains `fuzzy_engine.py` and `requirements.txt`.
(Or unzip `fuzzyheart_poc.zip` and open that folder.)

Tip: open the folder in VS Code (File > Open Folder) and use its terminal (Ctrl+`).

## 3. Create and activate a virtual environment

A virtual environment is a private folder (`.venv`) that holds this project's packages, so nothing is installed into your main Python.

**Windows (PowerShell):**
```
python -m venv .venv
.venv\Scripts\activate
```

**Mac / Linux:**
```
python3 -m venv .venv
source .venv/bin/activate
```

You should see `(.venv)` at the start of the terminal line.
- Create the environment **once**. Activate it **every time** you open a new terminal.
- If PowerShell refuses to activate, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## 4. Install the dependencies

Always use `python -m ...` instead of bare `pip`, `pytest` or `streamlit`. This avoids "Application Control policy has blocked this file" errors on Windows, because the small `.exe` launchers get blocked while `python.exe` does not.

```
python -m pip install -r requirements.txt
```

Success looks like "Successfully installed ...". A "new version of pip is available" notice is harmless.

## 5. Run the project

```
python -m pytest -q              # should show: 41 passed
python demo.py                   # command-line demo (5 cases + 1 invalid input)
python -m streamlit run app.py   # web interface at http://localhost:8501
```

- If Streamlit asks for an email, press Enter to skip.
- Stop the web app with **Ctrl+C** in the terminal.
- Try a healthy profile (age 25, BP 110, cholesterol 170, BMI 22) and a high-risk one (70, 165, 280, 34).

## 6. Contributing (team rules)

- Never commit directly to `main`. Work on `feature/<topic>-<initials>` branches.
- Every task is a GitHub Issue with one owner. Link it to your pull request.
- Every pull request needs review by at least one other member.
- Add a `.gitignore` containing `.venv/` and `__pycache__/` so the virtual environment is never pushed.
- Log your work in `CONTRIBUTIONS.md`.

```
git checkout -b feature/<topic>-<initials>
git add .
git commit -m "Describe your change"
git push -u origin feature/<topic>-<initials>
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `python` not found | Reinstall Python and tick "Add python.exe to PATH", or try `py` instead of `python` |
| `ModuleNotFoundError` | The virtual environment is not active, or step 4 did not finish. Activate it and rerun the install |
| "Application Control policy has blocked this file" | Use `python -m pip`, `python -m pytest`, `python -m streamlit` (not the bare commands) |
| Still blocked even with `python -m` | Install without a virtual environment: `deactivate`, then `python -m pip install --user -r requirements.txt`. On a managed laptop, do not try to disable the policy; ask IT or use another machine |
| Package fails to install on Python 3.14 | Install Python 3.12 and recreate the environment: delete `.venv`, then `py -3.12 -m venv .venv` |
| VS Code uses the wrong Python | Ctrl+Shift+P > "Python: Select Interpreter" > choose the one inside `.venv` |
| Browser does not open for Streamlit | Open http://localhost:8501 manually |

## Is this safe?

Reasonably, yes, but nothing is 100% risk-free:
- The app runs only on your own computer, stores no user data and makes no external API calls.
- `pip install` downloads code from PyPI. The packages in `requirements.txt` (numpy, scipy, networkx, scikit-fuzzy, streamlit, pytest) are well known. Do not add packages you do not recognise, and check spelling, since fake look-alike packages exist.
- The virtual environment keeps everything inside `.venv`; delete the folder to remove it all.
- Do not disable Windows security settings (such as Smart App Control) on a university-managed laptop.

## Disclaimer

FuzzyHeart gives a screening estimate only. It is not a medical diagnosis. Consult a doctor for any health decision.
