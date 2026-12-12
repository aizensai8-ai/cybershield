# ANTIGRAVITY.md: read this first (instructions for the AI agent)

You are helping a student run and demo **CyberShield**, a college mini project (phishing link checker
+ cyber awareness website). The student is not a programmer. Keep replies short and in plain English.
The project already works. **Your main job is to run it, not to change it.**

## 1. Facts about this computer
- Windows 11, PowerShell. Python 3.13 is started with `py`.
- Project folder: `C:\Users\jinka\Projects\cybershield`. Always run commands from this folder.
- A ready Python environment already exists in `.venv`. **Do not recreate it and do not run `pip install`**
  unless `.venv\Scripts\python.exe` is really missing.
- The trained model already exists: `models\cybershield_model.joblib`. **Do not retrain.**

## 2. How to start the website (do exactly this)
Run this in the terminal. The script waits for the server, so it is normal that it never "finishes":

```powershell
.venv\Scripts\python.exe app.py
```

- Run it as a **background / long-running** command. Do not wait for it to exit. It keeps running until Ctrl+C.
- When it prints `Running on http://127.0.0.1:5000`, open **http://127.0.0.1:5000** in the browser.
- Other way, which also opens the browser by itself: `powershell -ExecutionPolicy Bypass -File .\run.ps1`
  (a plain `.\run.ps1` is blocked by Windows, so always add `-ExecutionPolicy Bypass`).
- To stop it: press **Ctrl+C** in that terminal.

## 3. If something goes wrong
| Problem | Fix |
|---|---|
| `running scripts is disabled on this system` | Use `powershell -ExecutionPolicy Bypass -File .\run.ps1`, or the plain `python app.py` command above. |
| `Address already in use` / port 5000 busy | CyberShield is probably already running in another terminal. Open http://127.0.0.1:5000. If it doesn't load, stop the other terminal with Ctrl+C, then start again. Don't kill other programs. |
| `ModuleNotFoundError` (flask, sklearn...) | You used the wrong Python. Use `.venv\Scripts\python.exe`, not `python` or `py`. |
| `.venv` is missing | Then (only then) run: `py -m venv .venv` and `.venv\Scripts\python.exe -m pip install -r requirements.txt` |
| Model file missing | Then (only then) run `.venv\Scripts\python.exe train.py` (needs `data\raw\PhiUSIIL_Phishing_URL_Dataset.csv`). |
| Page looks old after a change | Stop with Ctrl+C, start again, then refresh the browser. |

## 4. How to check everything works
```powershell
.venv\Scripts\python.exe -m unittest discover -s tests
```
All **36** tests must say `OK`. `pytest` is not installed; use the command above.

Quick manual demo (also in `EXPLAIN.md`, section 8):
1. Home → click the example `paypal.com.account-verify.top` → Likely phishing, real owner shown.
2. Click `onlinesbi.sbi` → Looks safe.
3. **Ask** page → type "which algorithm did you use?", then "who won the IPL?" (it should refuse to guess).

## 5. Rules (please follow)
- **Do not change, create, move or delete ANY file unless the student clearly asks you to.**
  Starting the website, opening it in the browser and running the tests need no changes at all.
- **Don't change the detection** (`detector.py`, `url_tools.py`, `train.py`, the thresholds, or the model).
  The numbers in the presentation (88.0% accuracy, 94.7% precision, 97% on live links) were measured on
  this exact code. Changing it makes them wrong.
- Only edit files if the student asks. After any edit, run the tests in section 4.
- **Don't open, read or run anything outside this folder.** In particular never touch
  `C:\Users\jinka\Projects\smart-campus-lab`, `C:\Users\jinka\Projects\smart-campus` or `C:\Users\jinka\Projects\wifi-sensing`.
- Never print passwords, keys or tokens. There are none in this project; don't add any.
- Don't install or download anything without asking the student first, and say what it is.
- Don't `git push`, commit, or delete files unless the student asks.
- Don't delete `data\`, `models\` or `instance\` (dataset, trained model, history database).
- The site must stay on `127.0.0.1` (this laptop only). Don't change it to `0.0.0.0`.
- Only run `share.ps1` (public link) when the student asks for it. It makes the site reachable from the internet
  in "visitor mode" until its window is closed. `run.ps1` is always laptop-only.

## 6. Map of the project (for answering questions)
| File | What it is |
|---|---|
| `EXPLAIN.md` | **Plain-English explanation of everything. Read this to answer the student's questions.** |
| `app.py` | Flask web server: all pages and the `/api/check` and `/api/ask` APIs |
| `detector.py` | The brain: 2 ML models + 18 rules → one risk score and verdict |
| `url_tools.py` | Splits a link, finds the real owner, makes the 19 features |
| `train.py` | Trains Random Forest + Logistic Regression on the PhiUSIIL dataset |
| `assistant.py` | "Ask CyberShield": offline answer bot (checked answers + TF-IDF matching) |
| `database.py` | SQLite history in `instance\cybershield.db` |
| `quiz_data.py` | The 12 quiz questions |
| `full_link_test.py` | Live test script (needs downloaded lists; not needed for the demo) |
| `templates\`, `static\` | The web pages, CSS and JavaScript |
| `tests\test_cybershield.py` | The 36 automatic tests |
| `SCRIPT.md` | What to say on each presentation slide |

When the student asks "how does X work?", answer from `EXPLAIN.md` and the code, in simple words,
and say "that's not in the project files" instead of guessing.
