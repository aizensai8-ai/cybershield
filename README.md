# CyberShield: Phishing URL Detection and Cybersecurity Awareness System

A website that runs on your laptop. You paste a link and it tells you whether the link is
**safe**, **suspicious** or **likely phishing**, explains why, and teaches you how to spot scams yourself.

Built as a team project.

## Screenshots

| Check a link | Red flags in plain English |
|---|---|
| ![Result: risk score, verdict and the real owner](screenshots/2-result.png) | ![Red flags explained](screenshots/3-red-flags.png) |
| **Home** | **Learn page** |
| ![Home page](screenshots/1-home.png) | ![Lessons on scams](screenshots/4-learn.png) |

## Get the dataset (first time only)

The dataset (55 MB) is not in this repository. Download it once:

1. Open https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset and click **Download**.
2. Unzip it and put `PhiUSIIL_Phishing_URL_Dataset.csv` in the folder `data/raw/` inside this project.

## Start it

You need Windows and Python 3. Open PowerShell in the project folder and run:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

The first time, it creates a Python environment, installs the libraries and trains the model (about 30 seconds).
Your browser then opens at http://127.0.0.1:5000. Press `Ctrl+C` in PowerShell to stop it.

### Share a public link (optional)

```powershell
powershell -ExecutionPolicy Bypass -File .\share.ps1
```

This needs `tools\cloudflared.exe` ([Cloudflare's free tunnel](https://github.com/cloudflare/cloudflared/releases),
file `cloudflared-windows-amd64.exe`). It prints a random `https://….trycloudflare.com` link that works while the window
is open. Visitors' checks are never saved, they can't see or clear the dashboard, and each visitor is rate-limited.

## Other commands

Retrain the model (about 30 seconds):

```powershell
.\.venv\Scripts\python.exe train.py
```

Run the automatic tests (16 tests, they need the trained model):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Features

- **Check one link** → risk score (0–100%), verdict, the real owner, each red flag in plain English, and what to do next
- **Check many links** at once (up to 50)
- **Link anatomy**: splits the link into parts and highlights the real owner
- **Learn page**: lessons on fake links, typosquatting, UPI/OTP scams, fake .apk apps, and what to do if you're scammed (1930 / cybercrime.gov.in)
- **Quiz**: 12 questions with explanations and a leaderboard
- **Dashboard**: history, quiz scores, model report card
- **How it works** page: dataset, models, accuracy, confusion matrix, which clues matter most
- **JSON API**: `POST /api/check` with `{"url": "..."}`

## Privacy

- Runs only on this laptop (`127.0.0.1`). Other devices on your Wi-Fi can't open it, unless you run `share.ps1`.
- It **never opens the links** it checks. It only reads the text.
- No tracking, no outside fonts or scripts. History is stored in `instance/cybershield.db` on this laptop. You can delete it from the Dashboard.

## Files

| File | What it does |
|---|---|
| `url_tools.py` | Splits a link into parts and turns the website name into 19 numbers |
| `train.py` | Trains the two AI models on 235,795 real URLs and saves them |
| `detector.py` | Expert rules + AI → final risk score and reasons |
| `app.py` | The website (Flask): pages and routes |
| `database.py` | Saves history and quiz scores (SQLite) |
| `quiz_data.py` | Quiz questions and explanations |
| `templates/` | HTML pages |
| `static/` | Design (CSS) and small scripts (JS) |
| `tests/` | Automatic tests |
| `models/` | Trained model + `metrics.json` (accuracy numbers) |
| `data/raw/` | The dataset (PhiUSIIL, UCI) |

## Dataset

PhiUSIIL Phishing URL Dataset: Prasad, A. & Chandra, S. (2024), UCI Machine Learning Repository.
https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset (CC BY 4.0)
