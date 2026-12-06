# CyberShield: explained in plain English (for the viva)

## 1. The project in 3 lines

- People get scam links on SMS, WhatsApp and email. One click can steal passwords, OTPs or money.
- CyberShield checks a link **without opening it** and says: Looks safe / Suspicious / Likely phishing, with reasons.
- It also **teaches** people to spot scams themselves (lessons + quiz). That is the "awareness" part.

## 2. How it works (the flow)

```
Link  →  Split into parts  →  AI models (website name)  +  Expert rules (whole link)  →  Risk score + reasons  →  Advice & lessons
```

## 3. Each part, simply

### Part A: Splitting the link (`url_tools.py`)
- A link like `https://login.paypal.com.verify.top/webscr` has parts: protocol, sub-parts, **real owner**, path.
- The **real owner** (registered domain) is the last two words of the website name, e.g. `verify.top`.
  For endings like `.co.in` it's the last three words, e.g. `sbi.co.in`.
- Everything to the left of the owner can be typed by anyone. Scammers hide brand names there.
- We use Python's built-in `urllib` to split the link.

### Part B: The dataset
- **PhiUSIIL Phishing URL Dataset** (UCI, 2024): 235,795 real URLs, about 57% real and 43% phishing.
- **Cleaning:** we keep only the website name and remove duplicates → 219,036 unique sites.
- **Fair test:** 80% for training, 20% for testing. Sites with the same owner stay on the same side,
  so the model can't "memorise" an owner and cheat.

### Part C: The shortcut trap (important viva point)
- In the raw file, **every** real site starts with `https://www.` and has nothing after the name.
- So a silly rule, "starts with https://www. = safe", scores **99%** on this file. But in real life it fails:
  `https://github.com/pallets/flask` would be called phishing.
- Many projects report 99% accuracy because of this trap. We **removed it** by training only on the website name.
  Our number is lower but **honest**.

### Part D: AI model A, Random Forest (`train.py`)
- Turns each website name into **19 numbers (features)**. Examples: length, number of dots, hyphens, digits,
  how random the letters look (entropy), scary words (login, verify, kyc), brand name used by someone else,
  free-hosting site, how often this ending (.xyz, .top) was used by scammers in the training data.
- A Random Forest is **120 decision trees**. Each tree asks yes/no questions ("more than 2 hyphens?").
  They vote, and the share of "phishing" votes is the probability.

### Part E: AI model B, Logistic Regression on letter patterns
- Breaks the name into small pieces of 2–5 letters (e.g. `secu`, `-log`, `.xyz`). This is called **character n-grams**.
- **TF-IDF** gives each piece a weight: common everywhere = low weight, rare and telling = high weight.
- Logistic Regression learns which pieces appear in scam names and outputs a probability.

### Part F: Ensemble
- Final AI score = average of model A and model B. Two different views together are better than either one alone.

### Part G: Expert rules (`detector.py`)
18 checks a security expert would do by eye. Each one has a weight (how much risk it adds):

| Rule | Example | Why it's bad |
|---|---|---|
| IP address instead of name | `http://192.168.10.5/login` | Hides who owns it |
| `@` trick | `google.com@evil.ru` | Browser ignores text before `@` |
| Look-alike spelling | `paypa1.com`, `facebok.com` | Typosquatting. Uses **edit distance** (letters changed) and swaps like 0→o, 1→l |
| Foreign letters | `xn--pple-43d.com` (= `аpple.com`) | Looks identical to the real name |
| Brand used by someone else | `sbi-kyc-update.xyz` | Says SBI, but SBI doesn't own it |
| Shortened link | `bit.ly/...` | Hides the real destination |
| Redirect | `?url=http://...` | Sends you to a second site |
| File download | `.../SBI_YONO.apk` | Fake apps steal OTPs |
| Risky ending | `.top`, `.tk`, `.zip` | Data shows scammers prefer them |
| Free website builder | `*.web.app` | Anyone can create one in minutes |
| No https, many sub-parts, very long, many hyphens, encoded characters | | Common phishing signs |

### Part H: Combining into one score
- Rules: `rule score = 1 − (1−w1)(1−w2)...` so each red flag adds risk, but the total never goes past 100%.
- Final: `risk = 1 − (1 − 0.9 × AI score) × (1 − rule score)`.
- Known official sites (like `sbi.co.in`, `google.com`) are capped low, unless the link redirects or downloads a file.
- Shortened links are always "Suspicious", because we can't see where they go without opening them.
- **Below 35% = Looks safe · 35–64% = Suspicious · 65%+ = Likely phishing.**

### Part I: The website (`app.py`, `templates/`, `static/`)
- Built with **Flask** (a small Python web framework).
- Pages: Check link (one or many), Learn, Quiz, Dashboard, How it works. Plus a JSON API for future apps or a browser extension.
- Plain HTML/CSS/JS, no outside libraries, so it works offline. It also works on a phone screen.
- The design matches our presentation: ivory background, indigo accent, Fraunces headings and Inter text.
  The two font files are saved inside the project (`static/fonts/`, free SIL Open Font License), so nothing is loaded from the internet.
- Dangerous links are always shown as **plain text**, never as clickable links.

### Part J: Database (`database.py`)
- **SQLite** (built into Python) stores check history and quiz scores in one file on the laptop.
- Two tables: `checks` (url, owner, verdict, risk, time) and `quiz_attempts` (name, score, total, time).

### Part K: Awareness (Learn page + Quiz)
- Lessons: finding the real owner, spelling tricks, padlock myth, UPI scams, OTP/call scams, fake .apk apps,
  spear phishing, 6 safe habits, and what to do if scammed (**1930**, **cybercrime.gov.in**).
- Quiz: 12 real-life questions. After submitting you see the right answers and **why**. Scores go to a leaderboard.

### Part L: Testing (`tests/`)
- 16 automatic tests: link splitting, 12 real sites must be "safe", 13 scam links must be "phishing",
  short links "suspicious", bad input rejected, all pages load, quiz scoring, API, and HTML injection blocked.

## 4. Results (on 42,442 websites the models never saw)

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Random Forest (19 clues) | 86.5% | 92.6% | 68.0% | 78.4% |
| Logistic Regression (letter patterns) | 87.2% | 89.6% | 73.0% | 80.5% |
| **Ensemble (both)** | **88.0%** | **94.7%** | **70.7%** | **81.0%** |

- **Accuracy:** share of all sites judged correctly.
- **Precision:** when it says "phishing", how often it's right (94.7%, so few false alarms).
- **Recall:** of all phishing sites, how many it caught by name alone.
- These numbers are for the website **name only**. The expert rules catch more on full links (all 13 test scam links are caught).
- We also tried Gradient Boosting: no improvement (86.7%), so we kept the simpler, explainable model.

## 5. Honest limits

- Phishing pages on **hacked real websites** have normal names. Checking the name alone can't catch all of them.
- We never open the page (safer and private), so we can't read its content.
- The brand and official-site lists are hand-made (common Indian and global brands).
- New tricks appear, so the model should be retrained with fresh data.

## 6. Future scope

- A browser extension that uses the `/api/check` API to warn before a page opens
- Add page-content checks in a safe sandbox
- Auto-update with live phishing feeds
- WhatsApp/Telegram bot, multi-language lessons (Kannada, Hindi)

## 7. Likely viva questions

**Q: What is phishing?**
A: Pretending to be a trusted company or person to trick someone into giving passwords, OTPs or money, usually through a fake link.

**Q: Why not just use a blacklist?**
A: New scam sites appear every few minutes, before any list knows them. Our model judges **new** links by their patterns.

**Q: Why two models?**
A: Random Forest uses features we designed (explainable). Logistic Regression on letter patterns finds patterns we didn't think of. The average is more accurate (88.0%) than either alone.

**Q: Why is your accuracy 88% when papers say 99%?**
A: The dataset has a shortcut: all real URLs start with `https://www.`. Checking only that gives 99%, but it's useless in real life. We removed it and report the honest number on unseen sites.

**Q: What is a Random Forest?**
A: Many decision trees, each trained on a random part of the data. They vote. Voting reduces mistakes of any single tree.

**Q: What is TF-IDF?**
A: A way to turn text into numbers. A piece of text gets a high score if it's frequent in this item but rare overall.

**Q: What is edit distance?**
A: The number of single-letter changes to turn one word into another. `facebok` → `facebook` = 1. Small distance to a brand = likely fake.

**Q: What is a registered domain?**
A: The part of a website name someone actually bought, e.g. `paypal.com`. In `paypal.com.verify.top` the owner is `verify.top`.

**Q: Does https mean safe?**
A: No. It only means the connection is encrypted. Most phishing sites today also use https.

**Q: Is the user's data safe?**
A: Yes. It runs only on the laptop, never opens the link, sends nothing to the internet, and history can be deleted.

**Q: What is precision vs recall?**
A: Precision: of the sites we flagged, how many were really phishing. Recall: of all phishing sites, how many we flagged.

## 8. Demo order (5 minutes)

To start the app, open PowerShell in the project folder and run this (Windows blocks a plain `.\run.ps1`):

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

The browser opens by itself at http://127.0.0.1:5000. Press Ctrl+C in that window to stop it.

1. Home → click the example **paypal.com.account-verify.top** → show 97% risk, real owner, red flags.
2. Click **onlinesbi.sbi** → Looks safe, "official site".
3. Try **paypa1.com/login** → look-alike spelling caught.
4. **Many links** tab → paste a mix → table.
5. **Learn** page → Lesson 1 (find the real owner).
6. **Quiz** → answer 2–3 questions → show explanations.
7. **How it works** → shortcut trap, results table, confusion matrix, top clues.
8. **Dashboard** → history and leaderboard.

## 9. Suggested split for the 4 team members

- **Member 1:** Problem, dataset, cleaning, the shortcut trap (Parts B, C)
- **Member 2:** Features and the two AI models, results (Parts D, E, F, section 4)
- **Member 3:** Expert rules and combining the score (Parts A, G, H)
- **Member 4:** Website, database, awareness lessons and quiz, testing (Parts I, J, K, L)
