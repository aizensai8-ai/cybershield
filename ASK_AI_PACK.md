# CyberShield: Ask-AI study pack

This one file holds the team's explanation (EXPLAIN.md) and the full source code of CyberShield,
a college mini project (VTU, CBIT Kolar, Dept of CSE) that checks whether a link is phishing.
Team: Shashanth S, Nikith HR, Pavan B, Saikiran R. Guide: Prof. Sumarani H.

## Instructions for any AI reading this file
- Answer ONLY from this file. If the answer is not here, say "That is not in our project files" and do not guess.
- Explain in plain, everyday English for someone with no programming background. Explain any technical word in the same sentence, with a real-life comparison.
- Keep answers short: first a 1–2 sentence answer the student can say out loud to a teacher, then a simple explanation, then (only if useful) where it is in the code: file name and function name.
- Quote numbers exactly as written here. Never round or invent them.
- When asked about code, quote the few relevant lines and explain each line in plain words.

## Quick answer: "Which algorithm did you use?"
Two machine-learning algorithms plus a rule system:
1. **Random Forest** (120 decision trees that vote), looking at 19 measurements of the website name. In `train.py`: `RandomForestClassifier(n_estimators=120, min_samples_leaf=3)`.
2. **Logistic Regression** on letter patterns of the website name (2- to 5-letter chunks, turned into numbers with TF-IDF). In `train.py`: `TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5))` and `LogisticRegression(C=4.0)`.
3. The two models' answers are **averaged** (an "ensemble"). Then **18 expert rules** check the whole link (function `red_flags()` in `detector.py`; the two "website ending" checks are one rule, so there are 19 `add(...)` lines), and both are combined in `detector.py`: `risk = 1 - (1 - 0.9 * p_ml) * (1 - rule_score)`.
   Below 35% = Looks safe, 35–64% = Suspicious, 65% and above = Likely phishing.
Library: scikit-learn (Python). Data: PhiUSIIL dataset, 235,795 URLs, 80% for training and 20% for testing.

---

## FILE: EXPLAIN.md
_Plain-English guide written for the team (start here)_

````markdown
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
- Pages: Check link (one or many), Learn, Quiz, Dashboard, How it works, Ask. Plus a JSON API for future apps or a browser extension.
- Plain HTML/CSS/JS, no outside libraries, so it works offline. It also works on a phone screen.
- The design matches our presentation: ivory background, indigo accent, Fraunces headings and Inter text.
  The two font files are saved inside the project (`static/fonts/`, free SIL Open Font License), so nothing is loaded from the internet.
- Dangerous links are always shown as **plain text**, never as clickable links.
- **Shieldy**, a small pixel-art mascot we drew ourselves, sits on top of the check box. It breathes, blinks,
  looks around, wiggles its antenna, does small tricks by itself now and then, smiles when you point at it,
  and watches the box while you type. **Click it** and it does a random trick (jump, spin,
  wave, dance or a "scan" with its antenna light), shows happy eyes and hearts, and gives a **cyber-safety tip**.
  So even the mascot teaches awareness. On the **result page** Shieldy reacts to the verdict: happy with a green light
  for safe links, unsure with an amber light for suspicious ones, and worried (sweat drop, flashing red light) for phishing.
  It also sits in the footer with a tip. It's plain SVG, CSS and a little JavaScript (no images or libraries),
  and it stays still for people who turn off animations on their computer.

### Part J: Database (`database.py`)
- **SQLite** (built into Python) stores check history and quiz scores in one file on the laptop.
- Two tables: `checks` (url, owner, verdict, risk, time) and `quiz_attempts` (name, score, total, time).

### Part K: Awareness (Learn page + Quiz)
- Lessons: finding the real owner, spelling tricks, padlock myth, UPI scams, OTP/call scams, fake .apk apps,
  spear phishing, 6 safe habits, and what to do if scammed (**1930**, **cybercrime.gov.in**).
- Quiz: 12 real-life questions. After submitting you see the right answers and **why**. Scores go to a leaderboard.

### Part L: Testing (`tests/`)
- 36 automatic tests: link splitting, 12 real sites must be "safe", 13 scam links must be "phishing",
  short links "suspicious", bad input rejected, all pages load, quiz scoring, API, and HTML injection blocked.
- 8 of them check the Ask bot: 23 sample questions get the right answer, off-topic questions are refused,
  every code sample really exists, and the bot's result numbers match `models/metrics.json`.
- 12 of them check security (Part N): odd input never crashes the site, forms from other websites are blocked,
  visitors on the public link can't see or clear the history and are rate-limited,
  a wrong site address is refused, the security headers are sent, and no page has inline JavaScript.

### Part M: Ask CyberShield, the offline answer bot (`assistant.py`, `templates/ask.html`)
- A chat page (**Ask** in the menu) where anyone can type a question about the project and get an answer in plain words.
- It holds about 85 **checked answers** (with about 520 example questions), written from this file and the code. Each has a "Say it like this" line to say out loud.
- **How it matches:** your question and the example questions are turned into numbers with **TF-IDF** (letter pieces and words,
  the same idea as model B), and the closest answer wins. Filler words like "what" and "is" are ignored, and short forms
  like "wt algo u used" are understood.
- **Why it can't make things up:** it never writes new sentences. If nothing is close enough (score below 30%), it says
  "I don't have a checked answer" and suggests questions it knows.
- **Code** shown with an answer is read live from our own `.py` files, so it's always the real code.
- Offline, free, no API key, and questions are never saved. Honest limit: it only knows what we wrote into it, so it
  can't answer brand-new kinds of questions like ChatGPT. To teach it more, add an entry to `KB` in `assistant.py`.
- **Shieldy** sits on top of the chat too: its antenna flashes while it looks for an answer, it jumps happily
  when it finds a checked one, and it looks unsure when it doesn't know.

### Part N: Security of the website itself (`app.py`)
We attacked our own site with about 350 strange and hostile inputs (broken brackets, script tags, SQL tricks,
emoji, 2000-character links, wrong JSON). Two bugs made it crash; both are fixed and now tested. Protections:
- **Only this laptop:** the server listens on `127.0.0.1`, so other devices on the Wi-Fi can't open it.
- **No crashes on odd input:** a broken link like `http://[abc` now gets "doesn't look like a web address",
  and the APIs answer "bad request" instead of crashing.
- **CSRF blocked:** a bad website you visit can't secretly press our buttons (like "Clear history").
  Browsers label every form post with the site it came from (the `Origin` header); we refuse posts from other sites.
- **DNS rebinding blocked:** we only answer when the address is `127.0.0.1` or `localhost`.
- **XSS blocked:** everything typed is escaped by Jinja, dangerous links are never clickable, and a strict
  **Content-Security-Policy** header only lets our own script file run (so we removed all inline JavaScript).
- **Clickjacking blocked:** `X-Frame-Options: DENY`, so no site can hide CyberShield inside its own page.
- **SQL injection blocked:** the database uses `?` placeholders, never text glued into SQL.
- **Size limits:** max 200 KB per form, 50 links per bulk check, 2000 characters per link, 300 per question.
- **No secrets to steal:** no passwords or accounts; the session key is random on every start and never saved.
- **Libraries checked:** `pip-audit` (the Python Packaging Authority's scanner) found **no known vulnerabilities**
  in any of the 17 Python libraries we use (checked 12 Dec 2026).
- **Hides its version:** the server says only `CyberShield`, not the Flask/Python versions attackers look for.

**Sharing a public link (`share.ps1`, "visitor mode")**
Normally the site is laptop-only. When we want others to try it, `share.ps1` starts it on `127.0.0.1:5055` and
Cloudflare's free tunnel (`tools\cloudflared.exe`) gives a random `https://….trycloudflare.com` link. The laptop is
still never opened to the Wi-Fi: the tunnel connects out to Cloudflare, and visitors reach us through it, on HTTPS.
- Visitors' links, questions, quiz names and scores are **never saved**.
- Visitors **can't see the dashboard or clear the history** (that's the team's private data).
- **Rate limit:** each visitor gets 20 checks a minute (120 requests in all), and all visitors together 1500 a minute,
  so nobody can overload the laptop. Too many → a polite "Slow down" page (HTTP 429).
- In normal mode (`run.ps1`) anything that comes through a tunnel is refused, so the site can't be exposed by mistake.
- The link works only while the `share.ps1` window is open, and changes every time.
- Honest limits: Flask's built-in server is fine for a few visitors but not for heavy traffic, and if the laptop
  sleeps, the link stops. A permanent site would need a cloud server.

## 4. Results (on 42,442 websites the models never saw)

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Random Forest (19 clues) | 86.5% | 92.6% | 68.0% | 78.4% |
| Logistic Regression (letter patterns) | 87.2% | 89.6% | 73.0% | 80.5% |
| **Ensemble (both)** | **88.0%** | **94.7%** | **70.7%** | **81.0%** |

- **Accuracy:** share of all sites judged correctly.
- **Precision:** when it says "phishing", how often it's right (94.7% on the dataset test; on live links the full system had more false alarms, see the live test below).
- **Recall:** of all phishing sites, how many it caught by name alone.
- These numbers are for the website **name only**. The expert rules catch more on full links (all 13 test scam links are caught).
- We also tried Gradient Boosting: no improvement (86.7%), so we kept the simpler, explainable model.

### Live test of the full system (11 Dec 2026)
The table above tests the models on website names from the dataset. We also tested the **whole system** (models + 18 rules + final verdict) on live links with `full_link_test.py`. Every website name that appears in the training dataset was left out.

| Test set | Result |
|---|---|
| **299 live scam links** (OpenPhish feed, active on the test day) | **97.0% caught** as Likely phishing, 2 Suspicious, **7 missed** |
| **1,000 popular real sites** (Tranco top-sites list) | 67.9% Looks safe, 23.1% Suspicious, **9.0% wrongly called phishing** |

- **Why the false alarms:** most are companies' own service addresses, like `googleapis.com`, `apple-dns.net` and `cdninstagram.com`. They mention a brand but are not on our small official list, so the brand-misuse rule fires. A few unusual real names (like `mail.ru`) also look strange to the model.
- **Why some scams were missed:** look-alikes for brands not on our list, like `roblox.com.et`.
- **Honest limits of this test:** the real sites were tested as `https://site/` (no long paths), and many top sites are background services people rarely click. The scam feed is one day's snapshot.
- **Fix (future work):** a much bigger official-site list. We did **not** change the app after seeing these results, so the numbers are fair.
- Full results are saved in `models/full_link_test.json`. To repeat it: download the two lists, then run
  `.venv\Scripts\python.exe full_link_test.py feed.txt top-1m.csv.zip`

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

**Q: Chrome and Brave already warn about phishing sites. What is special about CyberShield?**
A: Browsers block sites that are already on a blacklist (Google Safe Browsing), and only after you click. CyberShield checks a link **before** you open it, catches **brand-new** scam sites by their pattern, **explains** exactly why a link is dangerous, and **teaches** people to spot scams themselves. We don't replace the browser; we add a layer before it.
- Works on links from WhatsApp and SMS, outside the browser, without opening them.
- Shows the real owner and each red flag. Browsers only say "Deceptive site ahead".
- Made for India: SBI/UPI/KYC tricks, fake `.apk` apps, 1930 and cybercrime.gov.in.
- Private: runs on the laptop and sends links to no company.
- Honest limit: for well-known scam sites, browsers have far more data and are better.

**Q: Is phishing really a big problem in India?**
A: Yes. Home Ministry replies in the Rajya Sabha put losses to cyber fraud at about **₹22,495 crore in 2025**, from about **24 lakh** complaints. Senior citizens and women lost **₹7,769 crore** of that. In 2024 the figure was about ₹22,845 crore.
- Real case (2025): in Hingoli, Maharashtra, a government employee opened a "wedding card" on WhatsApp that was really an `.apk` app, and about ₹1.9 lakh was taken within hours. Our `.apk` download rule flags exactly this.
- Human cost: police have linked harassment by illegal loan apps to suicides (for example, Hyderabad police tied such apps to three deaths in 2020).
- Helplines: **1930** for cyber fraud, **Tele-MANAS 14416** for mental-health support.
- Be careful with numbers: different reports count complaints differently (21.8 lakh to 28 lakh), so say "about 24 lakh complaints" and "according to Home Ministry replies in Parliament".

**Q: What is unique about CyberShield? Isn't VirusTotal or antivirus enough?**
A: Each existing tool does one part. Browsers warn when you open a site, mostly from a list. VirusTotal can check a link first, but it shows technical engine results, and submitted links are shared with its partners and community. Paid antivirus costs about ₹1,199–₹3,499 in the first year (Norton 360 Deluxe, Bitdefender Premium, India first-year prices) and renews higher. None of them explain the real owner and each red flag in plain words, teach with lessons and a quiz, or focus on Indian scams (SBI, UPI, KYC, `.apk`, 1930). CyberShield does all of these, free, and the link never leaves the laptop. Say "we did not find a free tool that does all of these together", not "nothing like this exists".

**Q: Your precision is 94.7%, but the live test had 9% false alarms. Which is true?**
A: Both, on different tests. 94.7% is for the ML models on website names from the dataset. The 9% is the whole system on popular real sites it had never seen, mostly companies' own service addresses that mention a brand (like `googleapis.com`) but are not on our official list. We report both honestly; the fix is a bigger official list.

**Q: Is the Ask page real AI? Can it give wrong answers?**
A: It's a small search system, not a chatbot like ChatGPT. It uses TF-IDF matching to pick the closest of our checked answers,
and says "I don't know" when nothing matches. So it can't invent facts. At worst it picks the wrong one of our answers for an
unusual question, which is why each answer shows its title. We chose this so it works offline and keeps questions private.

**Q: Can someone hack your website?**
A: Normally it only runs on this laptop (127.0.0.1), so nobody on the network can reach it. We attacked it ourselves with about
350 hostile inputs and fixed the two crashes we found. It blocks CSRF (other sites pressing our buttons), XSS (injected scripts,
with a strict Content-Security-Policy), clickjacking, DNS rebinding and SQL injection, and a scan of our libraries found no known
vulnerabilities. 12 automatic tests check the security.

**Q: How can other people open it?**
A: `share.ps1` gives a public HTTPS link through Cloudflare's free tunnel while our laptop runs it. Visitors are in "visitor mode":
nothing they check is saved, they can't see or clear our dashboard, and each one is rate-limited. Close the window and the link dies.
Honest limit: for a permanent site we'd host it on a cloud server.

**Q: How did you choose 0.9, 35% and 65%?**
A: Honestly, by hand, by checking our own sample links so that clear scams land above 65% and normal sites below 35%. They were not optimised on a separate validation set; doing that is future work.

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
9. **Ask** → type "which algorithm did you use?", then something off-topic like "who won the IPL?" to show it refuses to guess.

Before the demo, open **Dashboard** and clear the history (the screenshots for the PPT left some test checks there).

## 9. Suggested split for the 4 team members

- **Member 1:** Problem, dataset, cleaning, the shortcut trap (Parts B, C)
- **Member 2:** Features and the two AI models, results (Parts D, E, F, section 4)
- **Member 3:** Expert rules and combining the score (Parts A, G, H)
- **Member 4:** Website, database, awareness lessons and quiz, testing, Ask bot (Parts I, J, K, L, M)

## 10. The PPT and the report

- **Draft PPT (college format):** https://claude.ai/artifact/5n5WKd161ffhcu2RK5te7x
  - **30 slides**, in the order the department asks for: cover, contents, abstract, introduction, problem statement, why it matters,
    objectives, existing system, proposed system, what makes CyberShield unique, architecture (with a diagram), technologies, implementation,
    modules, screenshots, results, advantages, limitations, future scope, conclusion, thank you.
  - Every slide has the "Dept of CSE" footer and its page number. The page numbers are typed in, so if you move or add slides, fix them.
  - The **cover** opens with a blue band across the top: VTU logo on the left, college logo on the right, and the university,
    **C Byregowda Institute of Technology**, the department and the address in the middle. Below it: the project title,
    the 4 team members with USNs, the guide (Prof. Sumarani H) and the year 2026-27.
  - The logos are real files: VTU's from its Wikipedia page, the college emblem from cbitkolar.edu.in.
  - The screenshots are of our own running app. The numbers on the slides match section 4 above.
  - **What to say on each slide** is in [SCRIPT.md](SCRIPT.md), split between two speakers (slides 1–13 and 14–30, about 18 minutes). The same words are in each slide's speaker notes. At the end of SCRIPT.md there is a **10-minute version** (about 7 minutes of talking plus clicks and a short demo) for when time is short.
  - To print the draft copy: open the link and download it as **PDF**.
- **Older PPT (our own style):** https://claude.ai/artifact/NLP34FsXjupcnTANzuAzxw
- **Project report:** https://claude.ai/artifact/AG9e72uF1UZRPZvt4q6AhA
````

## FILE: README.md
_Short project readme_

````markdown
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
````

## FILE: detector.py
_THE BRAIN: loads the 2 models, runs the 18 rules, combines them into one risk score and verdict_

```python
"""
detector.py - the decision maker.

For one URL it:
  1. splits it into parts (url_tools.split_url)
  2. asks the machine learning model how "phishy" the website name looks
  3. runs red-flag rules that a security expert would check by eye
  4. combines both into one risk score (0-100%) and a verdict with reasons

It never opens the URL. It only reads the text.
"""

import re
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np

from url_tools import (BRANDS, FREE_HOSTS, SUSPICIOUS_WORDS, TRUSTED_DOMAINS,
                       brand_misuse, host_features, is_ip, split_url)

MODEL_PATH = Path(__file__).parent / "models" / "cybershield_model.joblib"

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy",
    "ow.ly", "buff.ly", "shorturl.at", "tiny.cc", "rebrand.ly", "s.id",
    "v.gd", "t.ly", "bl.ink", "short.io", "lnkd.in", "qrco.de", "surl.li",
}
RISKY_FILES = (".apk", ".exe", ".scr", ".bat", ".cmd", ".msi", ".jar", ".vbs",
               ".ps1", ".zip", ".rar", ".7z", ".iso", ".dmg", ".js", ".hta")
NEW_RISKY_ENDINGS = {"zip", "mov"}  # look like file names, abused since 2023

SAFE_LIMIT = 0.35      # below this -> Safe
PHISHING_LIMIT = 0.65  # at or above this -> Phishing

# Official names to compare look-alikes against, e.g. "paypal", "hdfcbank".
OFFICIAL_NAMES = {}
for _brand, _domains in BRANDS.items():
    for _d in _domains:
        _name = _d.split(".")[0]
        if len(_name) >= 4:
            OFFICIAL_NAMES.setdefault(_name, _d)

HOMOGLYPHS = [("rn", "m"), ("vv", "w"), ("0", "o"), ("1", "l"), ("3", "e"),
              ("4", "a"), ("5", "s"), ("7", "t"), ("8", "b"), ("@", "a"), ("!", "i")]


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Run: .venv\\Scripts\\python.exe train.py")
    return joblib.load(MODEL_PATH)


def edit_distance(a, b):
    """How many single-letter changes turn a into b (Levenshtein distance)."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def unswap(text):
    """Undo common look-alike swaps: 'paypa1' -> 'paypal', 'g00gle' -> 'google'."""
    for fake, real in HOMOGLYPHS:
        text = text.replace(fake, real)
    return text


def find_lookalike(name, reg):
    """Return (official_site, how) if this name imitates a famous brand."""
    if reg in TRUSTED_DOMAINS or not name:
        return None
    base = name.replace("-", "")
    swapped = unswap(base)
    tokens = name.split("-")
    for official, site in OFFICIAL_NAMES.items():
        # "amaz0n-offers" -> token "amaz0n" reads as "amazon"
        for t in tokens:
            if t != official and unswap(t) == official:
                return site, "swaps letters for look-alike characters"
        if base == official:
            continue  # same name, different ending -> handled by brand check
        if swapped == official:
            return site, "swaps letters for look-alike characters"
        if len(official) >= 6 and len(base) >= 5 and edit_distance(base, official) == 1:
            return site, "is one letter away from the real name"
        if len(official) >= 9 and edit_distance(base, official) == 2:
            return site, "is two letters away from the real name"
    return None


def ml_score(host):
    """Probability (0-1) that the website name is phishing, from the two models."""
    bundle = load_model()
    feats = np.array([host_features(host, bundle["tld_rates"])])
    p_rf = float(bundle["rf"].predict_proba(feats)[0, 1])
    p_lr = float(bundle["lr"].predict_proba(bundle["tfidf"].transform([host]))[0, 1])
    return p_rf, p_lr, (p_rf + p_lr) / 2


def red_flags(p):
    """The expert rules. Each flag has a weight: how much risk it adds."""
    flags = []

    def add(weight, title, detail, about_path=False):
        level = "high" if weight >= 0.35 else "medium" if weight >= 0.15 else "low"
        flags.append({"weight": weight, "title": title, "detail": detail,
                      "level": level, "about_path": about_path})

    host, reg, name = p["plain_host"], p["registered_domain"], p["domain_name"]
    full = p["raw"].lower()
    path_query = (p["path"] + "?" + p["query"]).lower()

    if is_ip(host):
        add(0.45, "Uses a number (IP address) instead of a website name",
            "Real companies use names like sbi.co.in. Raw numbers hide who owns the site.")
    if p["userinfo"]:
        add(0.40, "Has an '@' trick in the address",
            f"Your browser ignores everything before '@'. You would actually go to {host}.")
    if "xn--" in host or any(ord(c) > 127 for c in p["raw"]):
        try:
            shown = host.encode("ascii").decode("idna") if "xn--" in host else host
        except (UnicodeError, ValueError):
            shown = host
        add(0.40, "Uses foreign look-alike letters",
            f"This name really reads '{shown}'. Some letters from other alphabets "
            "look identical to English ones (e.g. Cyrillic 'а' vs English 'a').")

    look = find_lookalike(name, reg)
    if look:
        site, how = look
        add(0.55 if "look-alike" in how else 0.45, f"Imitates {site}",
            f"'{reg}' {how} ({site}). This is called typosquatting.")

    brand = brand_misuse(host)
    if brand and not look:
        add(0.40, f"Mentions '{brand}' but is not {brand}'s official site",
            f"The real owner is '{reg}'. Official {brand} sites are: "
            + ", ".join(BRANDS[brand][:3]) + ".")
    elif not brand:
        for b, owned in BRANDS.items():
            if len(b) >= 5 and b in path_query and reg not in owned:
                add(0.20, f"Brand name '{b}' appears in the page path",
                    f"Scammers put brand names after the domain to look official. Owner is still '{reg}'.",
                    about_path=True)
                break

    if reg in SHORTENERS:
        add(0.20, "Shortened link",
            "Short links hide the real destination. Expand it with the sender's official site or avoid it.")
    if p["typed_scheme"] == "http":
        add(0.12, "Not encrypted (http, not https)",
            "Anything you type can be read on the way. Note: https alone does NOT prove a site is safe.")
    subs = len(p["subdomain"].split(".")) if p["subdomain"] else 0
    if subs >= 3:
        add(0.25 if subs >= 4 else 0.15, f"{subs} extra parts before the real name",
            f"Long chains like '{p['subdomain']}.' push the real owner '{reg}' out of view.")

    words = sorted({w for w in SUSPICIOUS_WORDS if w in full})
    if words:
        w = 0.08 if len(words) == 1 else 0.15 if len(words) == 2 else 0.22
        add(w, "Pressure words: " + ", ".join(words[:5]),
            "Words like 'verify', 'login', 'kyc' are used to scare or rush you.")

    rate = load_model()["tld_rates"].get(p["tld"])
    if p["tld"] in NEW_RISKY_ENDINGS:
        add(0.20, f"Ending '.{p['tld']}' looks like a file name",
            "'.zip' and '.mov' websites are easily mistaken for downloads.")
    elif rate is not None and rate >= 0.85:
        add(0.15, f"Ending '.{p['tld']}' is popular with scammers",
            f"In our training data, {rate:.0%} of '.{p['tld']}' sites were phishing.")

    if any(host == f or host.endswith("." + f) for f in FREE_HOSTS):
        add(0.15, "Built on a free website service",
            "Anyone can make a free site in minutes, so scammers use these a lot. Not always bad.")
    if p["port"] and p["port"] not in (80, 443):
        add(0.15, f"Unusual port number :{p['port']}",
            "Normal websites don't need a port number in the address.")
    if "//" in p["path"] or re.search(r"(=|%3d)(https?|%68%74%74%70)", path_query) \
            or re.search(r"[?&](url|redirect|next|goto|dest|continue)=", path_query):
        add(0.20, "Redirects you to another website",
            "The link contains a second address. You may land somewhere other than you think.",
            about_path=True)
    if p["path"].lower().endswith(RISKY_FILES):
        ext = p["path"].lower().rsplit(".", 1)[-1]
        add(0.35, f"Downloads a .{ext} file",
            "Fake 'bank app' or 'KYC update' files (.apk, .exe) can steal OTPs and money. Install apps only from official stores.",
            about_path=True)
    if len(p["raw"]) > 100:
        add(0.10, f"Very long link ({len(p['raw'])} characters)",
            "Long links hide the important part. Phishing links are often very long.")
    if name.replace("xn--", "").count("-") >= 2:
        add(0.10, "Many hyphens in the name",
            f"'{reg}' strings words together, e.g. secure-login-update. Real brands rarely do.")
    if len(re.findall(r"%[0-9a-f]{2}", full)) >= 4:
        add(0.10, "Lots of hidden (encoded) characters",
            "Codes like %2F hide what the link really says.")
    return flags


def analyze(url):
    """Main function: URL text in, full report out."""
    url = (url or "").strip()
    if not url:
        return {"ok": False, "error": "Please paste a link to check."}
    if len(url) > 2000:
        return {"ok": False, "error": "That link is too long (over 2000 characters)."}
    try:
        p = split_url(url)
    except ValueError:
        return {"ok": False, "error": "That doesn't look like a web address. Example: https://example.com/login"}
    if not p["plain_host"] or "." not in p["plain_host"] and not is_ip(p["plain_host"]):
        return {"ok": False, "error": "That doesn't look like a web address. Example: https://example.com/login"}

    p_rf, p_lr, p_ml = ml_score(p["plain_host"])
    flags = red_flags(p)
    flags.sort(key=lambda f: f["weight"], reverse=True)

    # Each red flag adds risk: rule_score = 1 - (1-w1)(1-w2)...
    rule_score = 1 - float(np.prod([1 - f["weight"] for f in flags])) if flags else 0.0
    # Combine the model and the rules the same way.
    risk = 1 - (1 - 0.9 * p_ml) * (1 - rule_score)

    trusted = p["registered_domain"] in TRUSTED_DOMAINS and not p["userinfo"]
    if trusted:
        path_flags = [f for f in flags if f["about_path"]]
        path_score = 1 - float(np.prod([1 - f["weight"] for f in path_flags])) if path_flags else 0.0
        # A trusted site can still redirect you elsewhere or offer a risky file.
        risk = min(risk, 0.10 + 1.3 * path_score)
    if p["registered_domain"] in SHORTENERS:
        # We can't see where a short link goes without opening it, so never
        # call it "phishing" or "safe" - always "suspicious".
        risk = min(max(risk, SAFE_LIMIT + 0.05), PHISHING_LIMIT - 0.05)

    if risk >= PHISHING_LIMIT:
        verdict, css = "Likely phishing", "danger"
        advice = ["Do not open this link.", "Do not enter passwords, OTP, UPI PIN or card details.",
                  "If you already did: change your password and call your bank now.",
                  "Report it: cybercrime.gov.in or call 1930 (India cyber fraud helpline)."]
    elif risk >= SAFE_LIMIT:
        verdict, css = "Suspicious", "warn"
        advice = ["Be careful. Don't log in through this link.",
                  "Type the official website address yourself instead.",
                  "If someone sent it to you, confirm with them by phone."]
    else:
        verdict, css = "Looks safe", "safe"
        advice = ["No strong warning signs found.",
                  "Still check: did you expect this link? Is the spelling exactly right?",
                  "Never share OTP or UPI PIN, even on real websites."]

    good = []
    if trusted:
        good.append(f"'{p['registered_domain']}' is on our list of official, well-known websites.")
    if p["typed_scheme"] == "https":
        good.append("Uses https (encrypted). Good, but scammers can have https too.")
    if not flags:
        good.append("No red flags found by the expert rules.")
    if p_ml < 0.3:
        good.append("The AI model thinks the website name looks normal.")

    anatomy = [
        {"part": "Protocol", "value": (p["typed_scheme"] or "(not typed)") + "://", "role": "how your browser talks to the site"},
    ]
    if p["userinfo"]:
        anatomy.append({"part": "Hidden text before @", "value": p["userinfo"] + "@", "role": "IGNORED by your browser - a trick", "bad": True})
    if p["subdomain"]:
        anatomy.append({"part": "Sub-part", "value": p["subdomain"] + ".", "role": "anyone who owns the main name can write anything here"})
    anatomy.append({"part": "Real owner (main domain)", "value": p["registered_domain"], "role": "THIS is who you are actually talking to", "key": True})
    if p["port"]:
        anatomy.append({"part": "Port", "value": f":{p['port']}", "role": "door number on the server"})
    if p["path"] and p["path"] != "/":
        anatomy.append({"part": "Path", "value": p["path"], "role": "page on that site - can say anything"})
    if p["query"]:
        anatomy.append({"part": "Extra data", "value": "?" + p["query"], "role": "settings sent to the page"})

    return {
        "ok": True,
        "url": url,
        "verdict": verdict,
        "css": css,
        "risk": round(risk * 100),
        "ml_score": round(p_ml * 100),
        "ml_rf": round(p_rf * 100),
        "ml_lr": round(p_lr * 100),
        "rule_score": round(rule_score * 100),
        "owner": p["registered_domain"],
        "trusted": trusted,
        "flags": flags,
        "good": good,
        "advice": advice,
        "anatomy": anatomy,
    }
```

## FILE: url_tools.py
_Splits a link into parts and finds the real owner (registered domain); makes the 19 website-name features_

```python
"""
url_tools.py - breaks a URL into its parts and turns it into numbers.

Nothing here ever opens or visits the URL. We only read the text of the link.
"""

import ipaddress
import math
import re
from collections import Counter
from urllib.parse import urlsplit

# Endings that need 3 parts to name the owner, e.g. "sbi.co.in", "bbc.co.uk".
SECOND_LEVEL = {"co", "com", "org", "net", "gov", "edu", "ac", "nic", "res",
                "gen", "firm", "ind", "ne", "or", "go", "mil", "info",
                "bank", "fin"}  # RBI's new ".bank.in" bank domains

# Free website builders / hosting. Anyone can make "anything.web.app",
# so the real owner is the part before the platform name.
FREE_HOSTS = {
    "web.app", "firebaseapp.com", "repl.co", "replit.dev", "glitch.me",
    "github.io", "gitlab.io", "netlify.app", "vercel.app", "pages.dev",
    "workers.dev", "herokuapp.com", "blogspot.com", "weebly.com", "wixsite.com",
    "000webhostapp.com", "sites.google.com", "azurewebsites.net",
    "onrender.com", "ngrok.io", "ngrok-free.app", "wordpress.com",
    "square.site", "godaddysites.com", "webflow.io", "framer.app",
    "start.page", "my.canva.site", "ipfs.io", "r2.dev", "surge.sh",
}

SUSPICIOUS_WORDS = [
    "login", "log-in", "signin", "sign-in", "verify", "verification", "update",
    "secure", "security", "account", "banking", "confirm", "password", "wallet",
    "kyc", "otp", "reward", "bonus", "free", "gift", "prize", "lucky", "claim",
    "unlock", "suspend", "limited", "alert", "support", "helpdesk", "refund",
    "invoice", "payment", "recover", "authenticate", "webscr", "customer",
]

VOWELS = set("aeiou")

# Brand word -> the real websites that brand owns. Used to catch
# "paypal-secure-login.xyz" (says PayPal, but PayPal does not own it).
BRANDS = {
    "google": ["google.com", "google.co.in", "youtube.com", "gmail.com", "blogspot.com", "goo.gl"],
    "youtube": ["youtube.com", "youtu.be"],
    "gmail": ["gmail.com", "google.com"],
    "facebook": ["facebook.com", "fb.com", "fb.me"],
    "instagram": ["instagram.com"],
    "whatsapp": ["whatsapp.com", "whatsapp.net", "wa.me"],
    "amazon": ["amazon.com", "amazon.in", "amazon.co.uk", "amazonaws.com", "amzn.to"],
    "flipkart": ["flipkart.com"],
    "paypal": ["paypal.com", "paypal.me"],
    "apple": ["apple.com", "icloud.com"],
    "icloud": ["icloud.com", "apple.com"],
    "microsoft": ["microsoft.com", "live.com", "office.com", "outlook.com", "microsoftonline.com", "azure.com", "bing.com"],
    "outlook": ["outlook.com", "live.com", "microsoft.com", "office.com"],
    "office365": ["office.com", "microsoft.com"],
    "netflix": ["netflix.com"],
    "linkedin": ["linkedin.com"],
    "twitter": ["twitter.com", "x.com", "t.co"],
    "github": ["github.com", "github.io"],
    "wikipedia": ["wikipedia.org"],
    "yahoo": ["yahoo.com"],
    "dropbox": ["dropbox.com"],
    "adobe": ["adobe.com"],
    "telegram": ["telegram.org", "t.me"],
    "discord": ["discord.com", "discord.gg"],
    "binance": ["binance.com"],
    "coinbase": ["coinbase.com"],
    "metamask": ["metamask.io"],
    "steam": ["steampowered.com", "steamcommunity.com"],
    "sbi": ["sbi.co.in", "onlinesbi.sbi", "sbi.bank.in", "sbicard.com"],
    "onlinesbi": ["onlinesbi.sbi", "sbi.co.in"],
    "hdfc": ["hdfcbank.com", "hdfc.com", "hdfcbank.bank.in"],
    "icici": ["icicibank.com", "icici.bank.in"],
    "axisbank": ["axisbank.com", "axis.bank.in"],
    "kotak": ["kotak.com"],
    "paytm": ["paytm.com"],
    "phonepe": ["phonepe.com"],
    "irctc": ["irctc.co.in"],
    "uidai": ["uidai.gov.in"],
    "aadhaar": ["uidai.gov.in"],
    "incometax": ["incometax.gov.in"],
    "npci": ["npci.org.in"],
    "airtel": ["airtel.in"],
    "myntra": ["myntra.com"],
    "swiggy": ["swiggy.com"],
    "zomato": ["zomato.com"],
    "chase": ["chase.com"],
    "wellsfargo": ["wellsfargo.com"],
    "bankofamerica": ["bankofamerica.com"],
}

# Every official domain above, plus a few more well-known sites.
TRUSTED_DOMAINS = {d for doms in BRANDS.values() for d in doms} | {
    "x.com", "reddit.com", "stackoverflow.com", "openai.com", "anthropic.com",
    "claude.ai", "zoom.us", "jio.com", "india.gov.in", "digilocker.gov.in",
    "vtu.ac.in", "cybercrime.gov.in", "python.org", "w3schools.com",
    "geeksforgeeks.org", "kaggle.com",
}


def add_scheme(url):
    """People often type 'paypal.com' without http://. Add one so we can parse it."""
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    return url


def is_ip(host):
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        # Also catch hex / number-only hosts like 0x7f000001 or 3232235777
        return bool(re.fullmatch(r"(0x[0-9a-f]+|\d+)", host))


def clean_host(host):
    """Lower-case the host and drop a leading 'www.' (it tells us nothing)."""
    host = (host or "").lower().strip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def registered_domain(host):
    """
    The part of the host that someone actually bought / owns.
    'login.paypal.com.secure-check.xyz' -> 'secure-check.xyz'
    'www.sbi.co.in'                     -> 'sbi.co.in'
    'fake-bank.web.app'                 -> 'fake-bank.web.app'
    """
    host = clean_host(host)
    if not host or is_ip(host):
        return host
    for platform in FREE_HOSTS:
        if host == platform:
            return host
        if host.endswith("." + platform):
            before = host[: -len(platform) - 1].split(".")
            return before[-1] + "." + platform
    labels = host.split(".")
    if len(labels) >= 3 and labels[-2] in SECOND_LEVEL and len(labels[-1]) == 2:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def split_url(url):
    """Return a dict with every part of the URL, used by the rules and the web page."""
    raw = url.strip()
    full = add_scheme(raw)
    try:
        parts = urlsplit(full)
        host = parts.hostname or ""
        port = parts.port
    except ValueError:
        # Broken brackets or port, e.g. "http://[abc". Drop the brackets and read it as plain text.
        parts = urlsplit(full.replace("[", "").replace("]", ""))
        host, port = (parts.netloc.split("@")[-1].split(":")[0]).lower(), None

    host = host.lower()
    reg = registered_domain(host)
    plain_host = clean_host(host)
    sub = plain_host[: -len(reg)].rstrip(".") if reg and plain_host.endswith(reg) else ""
    tld = reg.split(".")[-1] if reg and not is_ip(reg) else ""
    return {
        "raw": raw,
        "scheme": parts.scheme.lower(),
        "typed_scheme": raw.lower().split("://")[0] if "://" in raw else "",
        "userinfo": parts.netloc.rsplit("@", 1)[0] if "@" in parts.netloc else "",
        "host": host,
        "plain_host": plain_host,
        "subdomain": sub,
        "registered_domain": reg,
        "domain_name": reg[: -len(tld) - 1] if tld else reg,
        "tld": tld,
        "port": port,
        "path": parts.path,
        "query": parts.query,
        "fragment": parts.fragment,
    }


def entropy(text):
    """How random the letters look. 'google' is low, 'xk7q2zr9' is high."""
    if not text:
        return 0.0
    counts = Counter(text)
    n = len(text)
    return -sum(c / n * math.log2(c / n) for c in counts.values())


def longest_consonant_run(text):
    best = run = 0
    for ch in text:
        if ch.isalpha() and ch not in VOWELS:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


# Order matters: the model is trained on the numbers in exactly this order.
FEATURE_NAMES = [
    "host_length", "num_dots", "num_subdomains", "num_hyphens", "num_digits",
    "digit_ratio", "is_ip", "has_punycode", "tld_length", "domain_name_length",
    "host_entropy", "vowel_ratio", "longest_label", "longest_consonant_run",
    "suspicious_words", "brand_in_host_not_owner", "is_free_hosting",
    "digit_letter_mix", "tld_phish_rate",
]

# Plain-English labels shown on the dashboard.
FEATURE_LABELS = {
    "host_length": "Length of the website name",
    "num_dots": "Number of dots",
    "num_subdomains": "Number of sub-parts before the real name",
    "num_hyphens": "Number of hyphens (-)",
    "num_digits": "Number of digits",
    "digit_ratio": "Share of digits",
    "is_ip": "Uses a raw IP address",
    "has_punycode": "Uses look-alike foreign letters",
    "tld_length": "Length of the ending (.com, .xyz...)",
    "domain_name_length": "Length of the owner's name",
    "host_entropy": "How random the letters look",
    "vowel_ratio": "Share of vowels",
    "longest_label": "Longest single part",
    "longest_consonant_run": "Longest run of consonants",
    "suspicious_words": "Scary words (login, verify...)",
    "brand_in_host_not_owner": "Brand name used by someone else",
    "is_free_hosting": "Free website builder",
    "digit_letter_mix": "Digits mixed into words",
    "tld_phish_rate": "How often this ending is used for phishing",
}


def brand_misuse(host):
    """Return the brand word if the host mentions a brand it does not belong to."""
    host = clean_host(host)
    reg = registered_domain(host)
    tokens = re.split(r"[.\-_]", host)
    for brand, owned in BRANDS.items():
        if reg in owned:
            continue
        # Long brand names can appear anywhere ("securepaypal").
        # Short ones must start a word, so "purchase" is not read as "chase".
        if len(brand) >= 6 and brand in host:
            return brand
        if any(t.startswith(brand) for t in tokens):
            return brand
    return ""


def host_features(host, tld_rates=None):
    """
    Turn a website name (host) into a list of numbers for the machine learning model.
    tld_rates: dict {ending: share of phishing seen in training}, learned in train.py.
    """
    host = clean_host(host)
    reg = registered_domain(host)
    tld = reg.split(".")[-1] if reg and not is_ip(host) else ""
    name = reg[: -len(tld) - 1] if tld else reg
    sub = host[: -len(reg)].rstrip(".") if host.endswith(reg) else ""
    letters = [c for c in host if c.isalpha()]
    labels = host.split(".")
    digits = sum(c.isdigit() for c in host)

    brand_hit = int(bool(brand_misuse(host)))

    rates = tld_rates or {}
    default_rate = rates.get("__default__", 0.5)

    return [
        len(host),
        host.count("."),
        len(sub.split(".")) if sub else 0,
        host.count("-"),
        digits,
        digits / max(len(host), 1),
        int(is_ip(host)),
        int("xn--" in host or any(ord(c) > 127 for c in host)),
        len(tld),
        len(name),
        entropy(host.replace(".", "")),
        sum(c in VOWELS for c in letters) / max(len(letters), 1),
        max((len(x) for x in labels), default=0),
        longest_consonant_run(host),
        sum(w in host for w in SUSPICIOUS_WORDS),
        brand_hit,
        int(any(host == p or host.endswith("." + p) for p in FREE_HOSTS)),
        len(re.findall(r"[a-z][0-9]|[0-9][a-z]", host)),
        rates.get(tld, default_rate),
    ]
```

## FILE: train.py
_Trains the 2 machine-learning models on the PhiUSIIL dataset and saves models/metrics.json_

```python
r"""
train.py - teaches the computer to tell phishing websites from real ones.

Run once:  .venv\Scripts\python.exe train.py
Output:    models/cybershield_model.joblib   (the trained "brain")
           models/metrics.json               (how well it did on unseen data)

Dataset: PhiUSIIL Phishing URL Dataset (UCI, 2024), 235,795 real URLs.
In that file label 1 = legitimate, 0 = phishing. We flip it so 1 = phishing.
"""

import json
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GroupShuffleSplit

from url_tools import (FEATURE_LABELS, FEATURE_NAMES, add_scheme, clean_host,
                       host_features, registered_domain)

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "raw" / "PhiUSIIL_Phishing_URL_Dataset.csv"
MODEL_DIR = ROOT / "models"


def get_host(url):
    try:
        return clean_host(urlsplit(add_scheme(str(url))).hostname or "")
    except ValueError:
        return ""


def scores(y_true, prob):
    pred = (prob >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, pred).ravel()
    return {
        "accuracy": round(accuracy_score(y_true, pred), 4),
        "precision": round(precision_score(y_true, pred), 4),
        "recall": round(recall_score(y_true, pred), 4),
        "f1": round(f1_score(y_true, pred), 4),
        "roc_auc": round(roc_auc_score(y_true, prob), 4),
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def main():
    if not DATA.exists():
        sys.exit(f"Dataset not found: {DATA}")
    t0 = time.time()
    print("1/6 Loading dataset ...")
    df = pd.read_csv(DATA, usecols=["URL", "label"], encoding_errors="replace")
    df["phishing"] = 1 - df["label"]
    total_rows = len(df)

    # Honesty check: the raw file has a shortcut. Every real site starts with
    # "https://www." and has no path. A model fed the full URL would just learn
    # that pattern and fail in real life. We measure it, then remove it.
    shortcut_pred = (~df["URL"].astype(str).str.startswith("https://www.")).astype(int)
    shortcut_acc = round(accuracy_score(df["phishing"], shortcut_pred), 4)

    print("2/6 Cleaning: keeping only the website name, removing duplicates ...")
    df["host"] = df["URL"].map(get_host)
    df = df[df["host"].str.len() > 0]
    conflict = df.groupby("host")["phishing"].nunique()
    df = df[~df["host"].isin(conflict[conflict > 1].index)]
    df = df.drop_duplicates("host").reset_index(drop=True)
    df["owner"] = df["host"].map(registered_domain)
    print(f"    {total_rows} rows -> {len(df)} unique website names")

    print("3/6 Splitting 80% train / 20% test (same owner never in both) ...")
    split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(split.split(df, groups=df["owner"]))
    train, test = df.iloc[train_idx], df.iloc[test_idx]
    y_train, y_test = train["phishing"].values, test["phishing"].values

    # How often each ending (.com, .xyz ...) was phishing in TRAINING data only.
    prior = y_train.mean()
    tld = train["owner"].str.split(".").str[-1]
    stats = pd.DataFrame({"tld": tld, "y": y_train}).groupby("tld")["y"].agg(["sum", "count"])
    smooth = 20
    tld_rates = ((stats["sum"] + smooth * prior) / (stats["count"] + smooth)).round(4).to_dict()
    tld_rates["__default__"] = round(float(prior), 4)

    print("4/6 Turning website names into numbers ...")
    X_train = np.array([host_features(h, tld_rates) for h in train["host"]])
    X_test = np.array([host_features(h, tld_rates) for h in test["host"]])

    print("5/6 Training model A (Random Forest) and model B (Logistic Regression) ...")
    rf = RandomForestClassifier(n_estimators=120, min_samples_leaf=3,
                                n_jobs=-1, random_state=42)
    rf.fit(X_train, y_train)
    p_rf = rf.predict_proba(X_test)[:, 1]

    tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                            max_features=150_000, sublinear_tf=True)
    T_train = tfidf.fit_transform(train["host"])
    T_test = tfidf.transform(test["host"])
    lr = LogisticRegression(max_iter=3000, C=4.0)
    lr.fit(T_train, y_train)
    p_lr = lr.predict_proba(T_test)[:, 1]

    p_ens = (p_rf + p_lr) / 2

    print("6/6 Measuring on the 20% the models never saw ...")
    importances = sorted(
        ({"feature": n, "label": FEATURE_LABELS[n], "importance": round(float(v), 4)}
         for n, v in zip(FEATURE_NAMES, rf.feature_importances_)),
        key=lambda d: d["importance"], reverse=True)

    metrics = {
        "dataset": "PhiUSIIL Phishing URL Dataset (UCI, 2024)",
        "rows_in_file": int(total_rows),
        "unique_sites_used": int(len(df)),
        "train_size": int(len(train)),
        "test_size": int(len(test)),
        "phishing_share": round(float(df["phishing"].mean()), 4),
        "shortcut_rule_accuracy": shortcut_acc,
        "models": {
            "Random Forest (19 hand-made clues)": scores(y_test, p_rf),
            "Logistic Regression (letter patterns)": scores(y_test, p_lr),
            "CyberShield ensemble (average of both)": scores(y_test, p_ens),
        },
        "feature_importance": importances,
        "trained_at": time.strftime("%Y-%m-%d %H:%M"),
        "training_seconds": round(time.time() - t0, 1),
    }

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump({"rf": rf, "tfidf": tfidf, "lr": lr, "tld_rates": tld_rates,
                 "feature_names": FEATURE_NAMES},
                MODEL_DIR / "cybershield_model.joblib", compress=3)
    (MODEL_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print()
    print(f"Shortcut trap (just checking 'https://www.'): {shortcut_acc:.2%} accuracy -> removed")
    for name, m in metrics["models"].items():
        print(f"{name:42s} accuracy {m['accuracy']:.2%}  precision {m['precision']:.2%}  "
              f"recall {m['recall']:.2%}  F1 {m['f1']:.2%}  AUC {m['roc_auc']:.3f}")
    print(f"Saved model to {MODEL_DIR}  ({metrics['training_seconds']} s)")


if __name__ == "__main__":
    main()
```

## FILE: app.py
_The Flask web server: every page and the /api/check address_

```python
r"""
app.py - the CyberShield website (runs only on this laptop).

Start:  .\run.ps1     then open http://127.0.0.1:5000   (only this laptop)
Share:  .\share.ps1   gives a public https link through a Cloudflare tunnel (visitor mode)

Pages:
  /           check one link or many links
  /learn      awareness lessons
  /quiz       awareness quiz with score
  /dashboard  history, quiz scores and model accuracy report
  /how        how the system works (for the viva)
  /ask        Ask CyberShield: offline answer bot about this project
  /api/check  JSON API, e.g. for a future browser extension
  /api/ask    JSON API used by the Ask page
"""

import json
import os
import random
import threading
import time
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, abort, g, jsonify, redirect, render_template, request, url_for

import database
from assistant import STARTERS, ask as ask_bot
from detector import PHISHING_LIMIT, SAFE_LIMIT, analyze
from quiz_data import QUESTIONS

ROOT = Path(__file__).parent
app = Flask(__name__)
app.config["SECRET_KEY"] = os.urandom(32)       # random on each start, never stored
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024   # refuse huge form posts
app.config["PUBLIC"] = os.environ.get("CYBERSHIELD_PUBLIC") == "1"   # set only by share.ps1

# ---- Security (see EXPLAIN.md, "Security of the website itself") ----
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}       # stops "DNS rebinding" tricks
TUNNEL_SUFFIX = ".trycloudflare.com"             # the public link made by share.ps1
PROXY_HEADERS = ("Cf-Connecting-IP", "X-Forwarded-For", "Forwarded")   # added by tunnels, never by a local browser
VISITOR_LIMIT = 120        # each visitor: at most 120 requests a minute (pages, styles, fonts)
VISITOR_POST_LIMIT = 20    # ...and at most 20 checks, quiz answers or questions a minute
ALL_VISITORS_LIMIT = 1500  # all visitors together, per minute, so the laptop never gets overloaded
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
       "font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; "
       "frame-ancestors 'none'")


_hits = defaultdict(deque)
_hits_lock = threading.Lock()


def host_name():
    return request.host.rsplit(":", 1)[0].strip("[]").lower()


def is_visitor():
    """True for someone using the public link, False for the person at this laptop."""
    return any(h in request.headers for h in PROXY_HEADERS) or host_name() not in ALLOWED_HOSTS


def over_limit(key, limit, now):
    """Sliding one-minute window: True if `key` already used up `limit` requests."""
    q = _hits[key]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= limit:
        return True
    q.append(now)
    return False


def visitor_rate_limited():
    who = (request.headers.get("Cf-Connecting-IP") or request.headers.get("X-Forwarded-For", "")
           .split(",")[0].strip() or request.remote_addr or "?")
    now = time.monotonic()
    with _hits_lock:
        if len(_hits) > 5000:   # forget visitors who left
            for k in [k for k, q in _hits.items() if not q or now - q[-1] > 60]:
                del _hits[k]
        if over_limit("all-visitors", ALL_VISITORS_LIMIT, now) or over_limit(who, VISITOR_LIMIT, now):
            return True
        return request.method == "POST" and over_limit(who + " post", VISITOR_POST_LIMIT, now)


@app.before_request
def security_checks():
    # Only answer when the address bar says 127.0.0.1 or localhost
    # (or, while sharing with share.ps1, the Cloudflare link).
    g.visitor = is_visitor()
    host = host_name()
    host_ok = host in ALLOWED_HOSTS or (app.config["PUBLIC"] and host.endswith(TUNNEL_SUFFIX))
    if not host_ok or (g.visitor and not app.config["PUBLIC"]):
        abort(400)   # normal mode: laptop only, even if someone points a tunnel at it
    if g.visitor and visitor_rate_limited():
        abort(429)
    # Forms may only be sent from our own pages, not from another website (stops CSRF).
    # Browsers always add an Origin header to a cross-site form post; our own pages send ours.
    if request.method == "POST" and not request.path.startswith("/api/"):
        origin = request.headers.get("Origin")
        if origin is not None and urlsplit(origin).netloc.lower() != request.host.lower():
            abort(403)


@app.after_request
def security_headers(res):
    res.headers["Content-Security-Policy"] = CSP                 # only our own scripts may run
    res.headers["X-Frame-Options"] = "DENY"                       # no hiding the site inside another page
    res.headers["X-Content-Type-Options"] = "nosniff"
    res.headers["Referrer-Policy"] = "same-origin"                # never tell other sites what was checked
    res.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    res.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    return res


def json_body():
    """The posted JSON object, or {} if the body is missing or not a JSON object."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}

TIPS = [
    "Banks never ask for your OTP, UPI PIN or password - not by call, SMS or email.",
    "Read the website name right before the first single '/'. That is the real owner.",
    "A padlock (https) means encrypted, not genuine. Scam sites have padlocks too.",
    "You never need to enter a UPI PIN to RECEIVE money.",
    "Install apps only from Play Store / App Store - never .apk files from links.",
    "Urgent threats (account blocked, power cut tonight) are a scammer's favourite trick.",
    "Lost money to fraud in India? Call 1930 or visit cybercrime.gov.in at once.",
    "Turn on two-factor authentication for email, Instagram and banking.",
]


def load_metrics():
    path = ROOT / "models" / "metrics.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


@app.context_processor
def common():
    return {"tip": random.choice(TIPS), "safe_limit": round(SAFE_LIMIT * 100),
            "phishing_limit": round(PHISHING_LIMIT * 100), "visitor": g.get("visitor", False)}


@app.get("/")
def home():
    return render_template("index.html", stats=database.stats())


@app.post("/check")
def check():
    url = request.form.get("url", "")
    result = analyze(url)
    if result["ok"] and not g.visitor:   # visitors' links are never saved
        database.save_check(result)
    return render_template("result.html", r=result)


@app.post("/bulk")
def bulk():
    lines = [l.strip() for l in request.form.get("urls", "").splitlines() if l.strip()][:50]
    results = []
    for line in lines:
        r = analyze(line)
        if r["ok"] and not g.visitor:
            database.save_check(r)
        else:
            r["url"] = line
        results.append(r)
    counts = {k: sum(1 for r in results if r.get("css") == k) for k in ("safe", "warn", "danger")}
    return render_template("bulk.html", results=results, counts=counts)


@app.get("/learn")
def learn():
    return render_template("learn.html")


@app.get("/quiz")
def quiz():
    return render_template("quiz.html", questions=list(enumerate(QUESTIONS)))


@app.post("/quiz")
def quiz_submit():
    review, score = [], 0
    for i, q in enumerate(QUESTIONS):
        picked = request.form.get(f"q{i}")
        picked = int(picked) if picked and picked.isdigit() else None
        correct = picked == q["answer"]
        score += correct
        review.append({**q, "picked": picked, "correct": correct})
    name = request.form.get("name", "").strip()[:40]
    if not g.visitor:   # visitors' names and scores are never saved
        database.save_quiz(name, score, len(QUESTIONS))
    return render_template("quiz_result.html", review=review, score=score,
                           total=len(QUESTIONS), name=name or "You")


@app.get("/dashboard")
def dashboard():
    if g.visitor:   # the history is private to this laptop
        return render_template("message.html", title="Dashboard is private",
                               text="The dashboard shows the check history saved on the CyberShield laptop, so only "
                                    "the team can see it. Your own checks are never saved. The model's accuracy "
                                    "report is on the How it works page."), 403
    return render_template("dashboard.html", stats=database.stats(), m=load_metrics())


@app.post("/history/clear")
def clear():
    if g.visitor:
        abort(403)
    database.clear_history()
    return redirect(url_for("dashboard"))


@app.get("/how")
def how():
    return render_template("how.html", m=load_metrics())


@app.get("/ask")
def ask_page():
    return render_template("ask.html", starters=STARTERS, reply=None)


@app.post("/ask")
def ask_submit():
    # Works without JavaScript. Questions are never saved.
    return render_template("ask.html", starters=STARTERS, reply=ask_bot(request.form.get("q", "")))


@app.post("/api/ask")
def api_ask():
    reply = ask_bot(str(json_body().get("q", "")))
    if reply.get("ok") and reply.get("page"):
        reply["page_url"] = url_for(reply["page"])
    return jsonify(reply), (200 if reply["ok"] else 400)


@app.post("/api/check")
def api_check():
    result = analyze(str(json_body().get("url", "")))
    if not result["ok"]:
        return jsonify(result), 400
    return jsonify(result)


@app.errorhandler(404)
def not_found(_):
    return render_template("message.html", title="Page not found",
                           text="That page doesn't exist."), 404


@app.errorhandler(400)
def bad_request(_):
    return render_template("message.html", title="Bad request",
                           text="Open CyberShield at http://127.0.0.1:5000 and try again."), 400


@app.errorhandler(403)
def forbidden(_):
    return render_template("message.html", title="Blocked for your safety",
                           text="This request came from another website, so CyberShield ignored it."), 403


@app.errorhandler(405)
def wrong_method(_):
    return render_template("message.html", title="Use the form",
                           text="Please use the buttons on the page instead of typing this address."), 405


@app.errorhandler(500)
def server_error(_):
    return render_template("message.html", title="Something went wrong",
                           text="Sorry, that didn't work. Go back and try again."), 500


@app.errorhandler(429)
def slow_down(_):
    return render_template("message.html", title="Slow down",
                           text="Too many requests in one minute. Wait a minute and try again."), 429


@app.errorhandler(413)
def too_big(_):
    return render_template("message.html", title="Too much text",
                           text="Please paste fewer links (max 50 at a time)."), 413


database.init_db()

if __name__ == "__main__":
    from werkzeug.serving import WSGIRequestHandler

    class QuietHandler(WSGIRequestHandler):
        server_version, sys_version = "CyberShield", ""   # don't reveal server and Python versions

    # 127.0.0.1 = only this laptop can open the site. Not visible on Wi-Fi.
    # share.ps1's tunnel also connects through 127.0.0.1, so the laptop is never opened to the network.
    app.run(host="127.0.0.1", port=int(os.environ.get("CYBERSHIELD_PORT", "5000")), debug=False,
            request_handler=QuietHandler)
```

## FILE: assistant.py
_Ask CyberShield: the offline answer bot (checked answers + TF-IDF matching)_

```python
"""
assistant.py - "Ask CyberShield", the project's offline answer bot.

How it works (plain English):
  - Below is a list of CHECKED answers about this project, written from
    EXPLAIN.md and the code. The bot never writes new sentences of its own,
    so it cannot invent facts.
  - When you type a question, it is compared with the example questions of
    every answer using TF-IDF (the same "letter pattern" idea our Logistic
    Regression model uses). The closest answer wins.
  - If nothing is close enough, it says so instead of guessing.
  - Code shown with an answer is read live from our own .py files, so it is
    always the real, current code.
  - Nothing is saved and nothing is sent to the internet.
"""

import ast
import re
from functools import lru_cache
from pathlib import Path

from markupsafe import Markup, escape
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).parent
MIN_SCORE = 0.30          # below this the bot says "I don't have a checked answer"
MAX_QUESTION = 300        # characters

# Each entry: id, questions (ways people may ask), say (one line to say out
# loud), answer (simple text: **bold**, `code`, lines starting "- " are bullets),
# code (optional: (file, function-or-name, text-to-start-at or None, max lines)),
# page (optional: a page of this website that shows it).
KB = [
    {
        "id": "hello",
        "questions": ["hi", "hello", "hey", "good morning", "what can you do", "help",
                      "who are you", "how do i use this"],
        "say": "I'm Ask CyberShield. I answer questions about this project using only checked answers.",
        "answer": "Ask me anything about **CyberShield**: the algorithms, the 18 rules, the results, "
                  "the dataset, the website, privacy, limits or the code.\n\n"
                  "I only use answers checked against our own files, so I never make things up. "
                  "If I don't know, I'll say so.",
    },
    {
        "id": "about",
        "questions": ["what is cybershield", "what is your project", "explain the project",
                      "what does this project do", "project summary", "tell me about your project",
                      "abstract", "what is the aim of the project", "objective of the project"],
        "say": "CyberShield checks whether a link is phishing without opening it, explains why, "
               "and teaches people to spot scams.",
        "answer": "- People get scam links on SMS, WhatsApp and email. One click can steal passwords, OTPs or money.\n"
                  "- CyberShield checks a link **without opening it** and says **Looks safe**, **Suspicious** "
                  "or **Likely phishing**, with the reasons.\n"
                  "- It also **teaches** people to spot scams themselves with lessons and a quiz. "
                  "That is the \"awareness\" part.",
    },
    {
        "id": "phishing",
        "questions": ["what is phishing", "define phishing", "meaning of phishing", "what is a phishing link",
                      "what is a scam link"],
        "say": "Phishing is pretending to be a trusted company or person to trick someone into giving "
               "passwords, OTPs or money, usually through a fake link.",
        "answer": "Phishing is like a thief wearing a fake bank uniform. The message looks like it is from SBI, "
                  "Amazon or a friend, but the link goes to the scammer's own website, where you are asked for "
                  "your password, OTP, UPI PIN or card details.",
    },
    {
        "id": "algorithm",
        "questions": ["which algorithm did you use", "what algorithm is used", "which machine learning algorithm",
                      "what model did you use", "which ml model", "what ai is used", "algorithms used in the project",
                      "which technique did you use", "what is the method used", "which classifier"],
        "say": "We used two machine-learning algorithms, Random Forest and Logistic Regression, averaged "
               "together, plus 18 expert rules. Both are combined into one risk score.",
        "answer": "- **Random Forest**: 120 decision trees that vote. It looks at **19 measurements** of the "
                  "website name, like its length, number of digits and its ending.\n"
                  "- **Logistic Regression**: learns which small letter patterns (2 to 5 letters, like `secu` "
                  "or `-log`) appear more in scam names. The text is turned into numbers with **TF-IDF**.\n"
                  "- The two answers are **averaged** (an \"ensemble\").\n"
                  "- Then **18 expert rules** check the whole link, and everything becomes one risk score.\n"
                  "- Library: **scikit-learn** in Python. Trained on the **PhiUSIIL** dataset.",
        "code": [("train.py", "main", "rf = RandomForestClassifier", 12)],
    },
    {
        "id": "random_forest",
        "questions": ["what is random forest", "explain random forest", "how does random forest work",
                      "why random forest", "how many trees", "what is n_estimators"],
        "say": "A Random Forest is many decision trees, each trained on a random part of the data. "
               "They vote, and voting reduces the mistakes of any single tree.",
        "answer": "Think of **120 judges** (trees). Each one asks simple yes/no questions about the website name, "
                  "like \"more than 2 hyphens?\" or \"is the ending .top?\". Each tree learned from a slightly "
                  "different random part of the data, so they make different mistakes.\n\n"
                  "They all vote. The share of \"phishing\" votes is the probability. In our project it uses "
                  "**19 features** and got **86.5% accuracy** alone.",
        "code": [("train.py", "main", "rf = RandomForestClassifier", 4)],
    },
    {
        "id": "decision_tree",
        "questions": ["what is a decision tree", "explain decision tree", "how does a tree decide"],
        "say": "A decision tree is a flowchart of yes/no questions that ends in an answer.",
        "answer": "Like a game of 20 questions: \"Is the ending .top?\" yes → \"More than 2 hyphens?\" yes → "
                  "\"phishing\". The computer picks the questions that split real and scam sites best. "
                  "A Random Forest uses 120 of these trees together.",
    },
    {
        "id": "logistic_regression",
        "questions": ["what is logistic regression", "explain logistic regression", "how does logistic regression work",
                      "why logistic regression", "letter patterns model", "what are character n-grams", "what is n-gram"],
        "say": "Logistic Regression gives each letter pattern a weight and adds them up into a probability "
               "that the name is phishing.",
        "answer": "- The website name is cut into small overlapping pieces of **2 to 5 letters** "
                  "(called **character n-grams**), like `secu`, `-log`, `.xyz`.\n"
                  "- **TF-IDF** turns those pieces into numbers.\n"
                  "- Logistic Regression learns a weight for each piece: pieces common in scam names push the "
                  "score up, pieces common in real names push it down. The total becomes a probability (0 to 100%).\n"
                  "- It finds patterns we didn't think of ourselves. Alone it got **87.2% accuracy**.",
        "code": [("train.py", "main", "tfidf = TfidfVectorizer", 7)],
    },
    {
        "id": "tfidf",
        "questions": ["what is tf-idf", "what is tfidf", "explain tf idf", "term frequency inverse document frequency",
                      "how is text converted to numbers"],
        "say": "TF-IDF turns text into numbers: a piece of text gets a high score if it's frequent in this "
               "item but rare overall.",
        "answer": "Computers only understand numbers, so text must be converted. TF-IDF gives each letter piece "
                  "a weight:\n"
                  "- common everywhere (like `.com`) → **low** weight, because it tells us little;\n"
                  "- rare and telling (like `-verify`) → **high** weight.\n\n"
                  "This chat bot uses the same idea to match your question to the right answer.",
    },
    {
        "id": "ensemble",
        "questions": ["why two models", "what is ensemble", "why combine models", "why not one model",
                      "how are the two models combined", "average of models",
                      "why two algorithms", "why use both algorithms"],
        "say": "Random Forest uses features we designed and Logistic Regression finds letter patterns we didn't "
               "think of. Their average is more accurate than either alone: 88.0%.",
        "answer": "Two different points of view make fewer mistakes together, like asking two doctors.\n"
                  "- Random Forest alone: **86.5%** accuracy\n"
                  "- Logistic Regression alone: **87.2%**\n"
                  "- Average of both (the ensemble we use): **88.0%** accuracy and **94.7%** precision",
        "code": [("train.py", "main", "p_ens = (p_rf + p_lr) / 2", 1),
                 ("detector.py", "ml_score", None, 10)],
    },
    {
        "id": "features",
        "questions": ["what are the 19 features", "which features did you use", "list the features",
                      "what is feature extraction", "what clues does the model use", "feature engineering",
                      "what inputs does the model take"],
        "say": "The Random Forest turns each website name into 19 numbers, like its length, digits, hyphens, "
               "scary words and how often its ending was used by scammers.",
        "answer": "The 19 features (from `url_tools.py`):\n"
                  "- length of the name, number of dots, sub-parts, hyphens, digits, share of digits\n"
                  "- raw IP address? foreign look-alike letters?\n"
                  "- length of the ending and of the owner's name\n"
                  "- how random the letters look (entropy), share of vowels, longest part, longest consonant run\n"
                  "- scary words (login, verify, kyc...), brand name used by someone else, free website builder\n"
                  "- digits mixed into words, and how often this ending (.top, .xyz) was phishing in the training data\n\n"
                  "The most important clue was the **ending's phishing rate** (29.7% of the forest's decisions).",
        "code": [("url_tools.py", "FEATURE_NAMES", None, 8)],
        "page": "how",
    },
    {
        "id": "feature_importance",
        "questions": ["which feature is most important", "top clues", "feature importance",
                      "what matters most to the model"],
        "say": "The most important clue was how often the website's ending, like .top or .xyz, was used for "
               "phishing in the training data.",
        "answer": "From `models/metrics.json`, the top clues of the Random Forest:\n"
                  "- How often this ending is used for phishing: **29.7%**\n"
                  "- Number of digits: **9.3%**\n"
                  "- Length of the website name: **8.8%**\n"
                  "- Share of digits: **8.6%**\n"
                  "- Number of sub-parts before the real name: **7.7%**\n\n"
                  "The full list is on the **How it works** page.",
        "page": "how",
    },
    {
        "id": "rules",
        "questions": ["what are the 18 rules", "list the expert rules", "what red flags do you check",
                      "what is the rule based part", "explain the rules", "heuristics used", "what checks are done"],
        "say": "18 checks a security expert would do by eye, like IP addresses, the @ trick, look-alike "
               "spelling, brand misuse, short links and .apk downloads. Each adds some risk.",
        "answer": "Each rule has a **weight** (how much risk it adds):\n"
                  "- IP address instead of a name, the `@` trick, foreign look-alike letters\n"
                  "- look-alike spelling of a brand (`paypa1.com`), brand used by someone else (`sbi-kyc-update.xyz`), "
                  "brand name in the page path\n"
                  "- shortened link, redirect to another site, file download (`.apk`, `.exe`)\n"
                  "- risky ending (`.top`, `.zip`), free website builder, unusual port number\n"
                  "- no https, many sub-parts, pressure words (verify, kyc), very long link, many hyphens, "
                  "hidden (encoded) characters\n\n"
                  "They are in the function `red_flags()` in `detector.py`.",
        "code": [("detector.py", "red_flags", "def add(", 8)],
    },
    {
        "id": "score",
        "questions": ["how is the risk score calculated", "how do you combine the model and rules", "final score formula",
                      "how is the final verdict decided", "what is the formula", "how does it decide phishing or safe"],
        "say": "Rule score = 1 minus the product of (1 minus each weight). Final risk = 1 − (1 − 0.9 × AI score) "
               "× (1 − rule score). Below 35% is safe, 65% and above is phishing.",
        "answer": "- Each red flag adds risk: `rule score = 1 − (1−w1)(1−w2)...`, so the total never goes past 100%.\n"
                  "- Final: `risk = 1 − (1 − 0.9 × AI score) × (1 − rule score)`.\n"
                  "- Known official sites (like `sbi.co.in`) are capped low, unless the link redirects or downloads a file.\n"
                  "- Shortened links are always **Suspicious**.\n"
                  "- **Below 35% = Looks safe · 35–64% = Suspicious · 65% and above = Likely phishing.**",
        "code": [("detector.py", "analyze", "# Each red flag adds risk", 5)],
    },
    {
        "id": "thresholds",
        "questions": ["how did you choose 35 and 65", "why 0.9", "how were thresholds chosen", "why 35 percent",
                      "why 65 percent", "are the thresholds tuned", "cut off values"],
        "say": "Honestly, by hand: we checked our own sample links so clear scams land above 65% and normal "
               "sites below 35%. Tuning them on a validation set is future work.",
        "answer": "We picked **0.9, 35% and 65%** by hand, by checking our own sample links. They were "
                  "**not** optimised on a separate validation set. Doing that is future work.\n\n"
                  "Say this honestly if asked. Judges respect it more than a made-up reason.",
        "code": [("detector.py", "SAFE_LIMIT", None, 1), ("detector.py", "PHISHING_LIMIT", None, 1)],
    },
    {
        "id": "owner",
        "questions": ["what is the real owner", "what is a registered domain", "how do you find the real owner",
                      "what is a domain", "explain paypal.com.account-verify.top", "what is a subdomain"],
        "say": "The registered domain is the part of a website name someone actually bought. In "
               "paypal.com.account-verify.top the owner is account-verify.top.",
        "answer": "- The **real owner** is usually the last two words of the website name: in "
                  "`paypal.com.account-verify.top` it is `account-verify.top`.\n"
                  "- For endings like `.co.in` it is the last three words, like `sbi.co.in`.\n"
                  "- Everything to the left can be typed by anyone, so scammers hide brand names there.\n"
                  "- Tip for users: read the name just before the first single `/`.",
        "code": [("url_tools.py", "registered_domain", None, 22)],
        "page": "learn",
    },
    {
        "id": "split",
        "questions": ["how is the link split", "what does url_tools do", "how do you parse the url",
                      "parts of a url", "what is urllib"],
        "say": "We split the link into protocol, sub-parts, real owner, ending and path using Python's "
               "built-in urllib.",
        "answer": "A link like `https://login.paypal.com.verify.top/webscr` has parts: the protocol (`https`), "
                  "sub-parts (`login.paypal.com`), the **real owner** (`verify.top`) and the path (`/webscr`). "
                  "`split_url()` in `url_tools.py` does this with Python's built-in `urllib`.",
        "code": [("url_tools.py", "split_url", None, 20)],
    },
    {
        "id": "dataset",
        "questions": ["which dataset did you use", "what is phiusiil", "where did you get the data", "dataset size",
                      "how many urls", "training data", "how much data"],
        "say": "The PhiUSIIL Phishing URL Dataset from UCI, 2024: 235,795 real URLs, about 57% real and 43% phishing.",
        "answer": "- **PhiUSIIL Phishing URL Dataset** (UCI Machine Learning Repository, 2024)\n"
                  "- **235,795** real URLs in the file\n"
                  "- After cleaning: **219,036** unique website names\n"
                  "- **176,594** used for training and **42,442** for testing",
    },
    {
        "id": "cleaning",
        "questions": ["how did you clean the data", "data preprocessing", "removing duplicates", "data cleaning steps"],
        "say": "We kept only the website name, removed duplicates and names labelled both ways, leaving 219,036 "
               "unique sites.",
        "answer": "- Keep only the **website name** (this also removes the shortcut, see \"99% trap\").\n"
                  "- Remove names that appear with both labels (real and phishing).\n"
                  "- Remove duplicates → **219,036** unique website names.",
        "code": [("train.py", "main", "df[\"host\"] = df[\"URL\"].map(get_host)", 5)],
    },
    {
        "id": "split_fair",
        "questions": ["how did you split train and test", "train test split", "80 20 split", "is the test fair",
                      "what is groupshufflesplit", "how do you avoid cheating"],
        "say": "80% for training and 20% for testing, and sites with the same owner always stay on the same side, "
               "so the model can't memorise an owner and cheat.",
        "answer": "We used `GroupShuffleSplit`: 80% train, 20% test, grouped by **real owner**. So `mail.abc.com` "
                  "and `shop.abc.com` are never split across train and test. The test sites are truly new to the "
                  "model.",
        "code": [("train.py", "main", "split = GroupShuffleSplit", 3)],
    },
    {
        "id": "shortcut",
        "questions": ["why is accuracy only 88", "why not 99 percent", "papers report 99 percent", "what is the shortcut trap",
                      "why is your accuracy low", "other projects have higher accuracy", "99 percent accuracy"],
        "say": "The dataset has a shortcut: every real URL starts with https://www. Checking only that gives 99%, "
               "but it's useless in real life. We removed it, so our 88% is honest.",
        "answer": "- In the raw file **every** real site starts with `https://www.` and has nothing after the name.\n"
                  "- So a silly rule, \"starts with https://www. = safe\", scores **99%** (98.96%) on this file.\n"
                  "- In real life it fails: `https://github.com/pallets/flask` would be called phishing.\n"
                  "- We **removed** the trap by training only on the website name. Lower number, but honest.\n\n"
                  "This is one of our strongest viva points.",
        "code": [("train.py", "main", "# Honesty check", 6)],
        "page": "how",
    },
    {
        "id": "results",
        "questions": ["what is your accuracy", "results of the project", "how accurate is it", "performance of the model",
                      "precision recall f1 values", "evaluation metrics", "what are the results",
                      "accuracy of the model", "model accuracy"],
        "say": "On 42,442 websites the models never saw, the ensemble got 88.0% accuracy, 94.7% precision, "
               "70.7% recall and 81.0% F1.",
        "answer": "On **42,442** websites the models never saw:\n"
                  "- Random Forest: 86.5% accuracy, 92.6% precision, 68.0% recall, 78.4% F1\n"
                  "- Logistic Regression: 87.2%, 89.6%, 73.0%, 80.5%\n"
                  "- **Ensemble (used): 88.0% accuracy, 94.7% precision, 70.7% recall, 81.0% F1**\n\n"
                  "These are for the website **name only**. On full links the rules catch more: all 13 test scam "
                  "links are caught, and 97% of 299 live scam links.",
        "page": "how",
    },
    {
        "id": "metrics_meaning",
        "questions": ["what is precision", "what is recall", "precision vs recall", "what is f1 score",
                      "what is accuracy", "difference between precision and recall"],
        "say": "Precision: of the sites we flagged, how many were really phishing. Recall: of all phishing sites, "
               "how many we flagged.",
        "answer": "- **Accuracy**: share of all sites judged correctly.\n"
                  "- **Precision**: when it says \"phishing\", how often it's right (94.7% on the dataset test).\n"
                  "- **Recall**: of all phishing sites, how many it caught by name alone (70.7%).\n"
                  "- **F1**: one number that balances precision and recall (81.0%).\n\n"
                  "Example: a fire alarm with high precision rarely rings for toast; high recall means it rarely "
                  "misses a real fire.",
    },
    {
        "id": "confusion",
        "questions": ["what is a confusion matrix", "show confusion matrix", "true positive false positive",
                      "how many mistakes", "false positives and false negatives"],
        "say": "A confusion matrix counts right and wrong answers of each kind. For our ensemble: 10,833 scams "
               "caught, 605 false alarms, 4,484 scams missed, 26,520 real sites correct.",
        "answer": "For the ensemble on the 42,442 test sites:\n"
                  "- Scams correctly caught (true positives): **10,833**\n"
                  "- Real sites correctly passed (true negatives): **26,520**\n"
                  "- False alarms on real sites (false positives): **605**\n"
                  "- Scams missed by the name alone (false negatives): **4,484**",
        "page": "how",
    },
    {
        "id": "other_models",
        "questions": ["did you try other models", "why not gradient boosting", "why not deep learning", "why not neural network",
                      "why not xgboost", "why not svm", "why not lstm or cnn"],
        "say": "We also tried Gradient Boosting: no improvement (86.7%), so we kept the simpler, explainable models.",
        "answer": "- We tried **Gradient Boosting**: 86.7%, no better, so we kept the simpler models.\n"
                  "- We chose Random Forest and Logistic Regression because they are fast on a normal laptop, "
                  "need no special hardware, and their decisions can be explained.\n"
                  "- We did not try deep learning (neural networks). A bigger model with more data is possible "
                  "future work.",
    },
    {
        "id": "live_test",
        "questions": ["did you test on real links", "live test results", "real world testing", "openphish test",
                      "tranco test", "full link test", "how does it work on new links"],
        "say": "We tested the whole system on live links: it caught 97% of 299 live scam links, but wrongly called "
               "9% of 1,000 popular real sites phishing.",
        "answer": "Done on 11 Dec 2026 with `full_link_test.py`. Sites in the training data were left out.\n"
                  "- **299 live scam links** (OpenPhish feed): **97.0% caught**, 2 Suspicious, **7 missed**\n"
                  "- **1,000 popular real sites** (Tranco list): 67.9% Looks safe, 23.1% Suspicious, "
                  "**9.0% wrongly called phishing**\n\n"
                  "We did **not** change the app after seeing these results, so the numbers are fair.",
    },
    {
        "id": "false_alarms",
        "questions": ["why false alarms", "94.7 precision but 9 percent false alarms", "which is true precision or live test",
                      "why are real sites called phishing", "false positive problem", "why was googleapis flagged", "false positives in the live test", "why false positives", "why so many false alarms"],
        "say": "Both are true, on different tests. 94.7% is the models on dataset names. The 9% is the whole system "
               "on popular real sites, mostly companies' own service addresses not on our official list.",
        "answer": "- Most false alarms were companies' own service addresses like `googleapis.com`, `apple-dns.net` "
                  "and `cdninstagram.com`. They mention a brand but are not on our small official list, so the "
                  "brand-misuse rule fires.\n"
                  "- A few unusual real names (like `mail.ru`) look strange to the model.\n"
                  "- **Fix (future work):** a much bigger official-site list.",
    },
    {
        "id": "missed",
        "questions": ["which scams were missed", "why did it miss some phishing", "false negatives in live test",
                      "can scammers fool it", "what if the website is hacked", "hacked website"],
        "say": "It missed look-alikes for brands not on our list, like roblox.com.et, and it can't fully catch "
               "scam pages on hacked real websites.",
        "answer": "- In the live test, 7 of 299 scams were missed, mostly look-alikes for brands **not on our list**, "
                  "like `roblox.com.et`.\n"
                  "- Scam pages on **hacked real websites** have normal names, so checking the name can't catch all of them.",
    },
    {
        "id": "blacklist",
        "questions": ["why not use a blacklist", "why not google safe browsing", "why not a list of bad sites",
                      "what is wrong with blacklists"],
        "say": "New scam sites appear every few minutes, before any list knows them. Our model judges new links "
               "by their patterns.",
        "answer": "A blacklist is like a list of known thieves' photos: it can't catch a new thief. Scam sites "
                  "are created and thrown away within hours. CyberShield looks at **how** the link is built, "
                  "so it can flag a site created five minutes ago.",
    },
    {
        "id": "browsers",
        "questions": ["chrome already warns", "what about browser warnings", "brave and chrome block phishing",
                      "why do we need this if browsers protect", "difference from chrome"],
        "say": "Browsers block sites already on a blacklist, and only after you click. CyberShield checks before "
               "you open, catches new sites, explains why, and teaches.",
        "answer": "- Works on links from **WhatsApp and SMS**, outside the browser, without opening them.\n"
                  "- Shows the **real owner and each red flag**. Browsers only say \"Deceptive site ahead\".\n"
                  "- Made for India: SBI/UPI/KYC tricks, fake `.apk` apps, 1930 and cybercrime.gov.in.\n"
                  "- Private: sends links to no company.\n"
                  "- Honest limit: for well-known scam sites, browsers have far more data and are better. "
                  "We add a layer **before** the browser, we don't replace it.",
    },
    {
        "id": "unique",
        "questions": ["what is unique about your project", "what is new in your project", "virustotal already exists",
                      "why not antivirus", "novelty", "how is it different from existing tools", "existing system"],
        "say": "Each existing tool does one part. We did not find a free tool that explains the real owner and each "
               "red flag, teaches, focuses on Indian scams and keeps links on the laptop, all together.",
        "answer": "- **Browsers** warn when you open a site, mostly from a list.\n"
                  "- **VirusTotal** checks a link first, but shows technical engine results, and submitted links "
                  "are shared with its partners and community.\n"
                  "- **Paid antivirus** costs about ₹1,199–₹3,499 in the first year.\n"
                  "- **CyberShield** explains in plain words, teaches with lessons and a quiz, focuses on Indian "
                  "scams, is free, and the link never leaves the laptop.\n\n"
                  "Say \"we did not find a free tool that does all of these together\", not \"nothing like this exists\".",
    },
    {
        "id": "privacy",
        "questions": ["is user data safe", "privacy", "does it send data to the internet", "is it secure",
                      "where is data stored", "do you open the link", "is it offline",
                      "is my data sent anywhere", "is user data shared", "is my information safe", "data privacy"],
        "say": "Yes. It runs only on the laptop, never opens the link, sends nothing to the internet, and "
               "history can be deleted.",
        "answer": "- The website runs at `127.0.0.1`, so only this laptop can open it.\n"
                  "- The link is **never opened**, only read as text.\n"
                  "- Nothing is sent to any company. Fonts are saved inside the project too.\n"
                  "- History is in a small file on the laptop and can be cleared from the Dashboard.\n"
                  "- This answer bot also saves nothing and works offline.",
    },
    {
        "id": "https",
        "questions": ["does https mean safe", "padlock means safe", "is https secure", "what is http vs https"],
        "say": "No. https only means the connection is encrypted. Most phishing sites today also use https.",
        "answer": "The padlock means nobody can read what you send on the way. It does **not** mean the site is "
                  "genuine: scammers get padlocks for free too. That's why \"no https\" adds only a small weight "
                  "(12%) in our rules.",
        "page": "learn",
    },
    {
        "id": "lookalike",
        "questions": ["what is edit distance", "how do you catch paypa1", "look alike spelling", "typosquatting",
                      "how do you detect fake spellings", "levenshtein distance",
                      "how does it catch paypa1.com", "fake spelling like paypa1"],
        "say": "Edit distance is the number of single-letter changes to turn one word into another. facebok to "
               "facebook is 1. A small distance to a brand means likely fake.",
        "answer": "- We compare the owner's name with famous brands.\n"
                  "- First we undo common swaps like `0→o`, `1→l`, `rn→m`, so `paypa1` reads as `paypal`.\n"
                  "- Then **edit distance** counts letter changes. 1 or 2 changes from a brand = imitation "
                  "(\"typosquatting\").",
        "code": [("detector.py", "edit_distance", None, 11)],
    },
    {
        "id": "homoglyph",
        "questions": ["what are foreign look-alike letters", "what is punycode", "what is xn--", "homoglyph attack",
                      "cyrillic letters trick"],
        "say": "Some letters from other alphabets look identical to English ones. Browsers write such names "
               "starting with xn--, and we flag them.",
        "answer": "`xn--pple-43d.com` is really `аpple.com` written with a Russian (Cyrillic) **а**. It looks "
                  "the same to your eyes but is a different website. Our rule adds **40%** risk when it sees "
                  "`xn--` or non-English letters.",
    },
    {
        "id": "shorteners",
        "questions": ["why are short links suspicious", "what about bit.ly", "shortened url", "tinyurl"],
        "say": "We can't see where a short link goes without opening it, so it's always Suspicious, never safe "
               "or phishing.",
        "answer": "Links like `bit.ly/...` hide the real destination. Opening them would break our \"never open "
                  "the link\" promise, so CyberShield always marks them **Suspicious** and tells the user to be careful.",
        "code": [("detector.py", "analyze", "if p[\"registered_domain\"] in SHORTENERS", 4)],
    },
    {
        "id": "trusted",
        "questions": ["how do you know official sites", "trusted domains", "official site list", "why is sbi safe",
                      "whitelist"],
        "say": "We keep a hand-made list of official sites of common Indian and global brands. Those are capped "
               "low unless the link redirects or downloads a file.",
        "answer": "- The list is in `url_tools.py` (`BRANDS` and `TRUSTED_DOMAINS`), for example `sbi.co.in`, "
                  "`onlinesbi.sbi`, `google.com`.\n"
                  "- If the real owner is on it, the risk is capped low.\n"
                  "- Exception: a redirect or a risky file download still raises the risk.\n"
                  "- Limit: the list is small, which caused most false alarms in the live test.",
        "code": [("detector.py", "analyze", "trusted = p[\"registered_domain\"]", 6)],
    },
    {
        "id": "apk",
        "questions": ["apk rule", "fake app download", "why flag apk files", "file download rule", "wedding card scam"],
        "say": "Links that download .apk, .exe and similar files add 35% risk, because fake apps steal OTPs.",
        "answer": "Scammers send fake bank apps or \"wedding cards\" as `.apk` files. Once installed they read your "
                  "SMS and OTPs. Real case: in Hingoli (2025), a fake WhatsApp wedding card `.apk` took about "
                  "₹1.9 lakh. Our download rule flags exactly this.",
        "code": [("detector.py", "RISKY_FILES", None, 2)],
    },
    {
        "id": "brand_misuse",
        "questions": ["brand misuse rule", "how do you detect sbi-kyc-update", "brand name in url",
                      "mentions a brand but is not official"],
        "say": "If a website name contains a brand like SBI but the real owner isn't one of SBI's official sites, "
               "we add 40% risk.",
        "answer": "`sbi-kyc-update.xyz` says SBI, but its real owner is `sbi-kyc-update.xyz`, not `sbi.co.in`. "
                  "The function `brand_misuse()` finds this.",
        "code": [("url_tools.py", "brand_misuse", None, 16)],
    },
    {
        "id": "endings",
        "questions": ["risky endings", "why is .top risky", "tld rule", "what is a tld", "domain ending"],
        "say": "The ending is the last part, like .com or .top. Endings that were mostly phishing in our training "
               "data add risk.",
        "answer": "- An ending (TLD) is the last part: `.com`, `.in`, `.top`, `.xyz`.\n"
                  "- From the training data we measured how often each ending was phishing. If it's 85% or more, "
                  "the rule adds 15%.\n"
                  "- `.zip` and `.mov` add 20% because they look like file names.",
    },
    {
        "id": "redirect",
        "questions": ["redirect rule", "what is an open redirect", "url= in the link"],
        "say": "If the link contains another web address, like ?url=http://..., it may send you to a second site, "
               "so we add 20% risk.",
        "answer": "Scammers hide the real destination inside a link from a trusted site. CyberShield spots a second "
                  "web address inside the link and warns, even on official sites.",
    },
    {
        "id": "entropy",
        "questions": ["what is entropy", "random letters", "how random the letters look"],
        "say": "Entropy measures how random the letters look. Scam names like xk7qz-login often look random.",
        "answer": "Real names are made of words people can say. Machine-made scam names like `a8x3kq.top` mix "
                  "letters randomly. Entropy gives a higher number for more random-looking names. It's one of the 19 features.",
        "code": [("url_tools.py", "entropy", None, 8)],
    },
    {
        "id": "flow",
        "questions": ["what happens when i click check", "explain the flow", "step by step working", "how does it work",
                      "working of the system", "architecture"],
        "say": "Link → split into parts → two AI models on the website name plus 18 rules on the whole link → "
               "one risk score with reasons → advice and lessons.",
        "answer": "1. You paste a link and press Check.\n"
                  "2. `split_url()` finds the parts and the real owner.\n"
                  "3. The two ML models score the website name.\n"
                  "4. The 18 rules check the whole link.\n"
                  "5. Both become one risk score and a verdict with reasons.\n"
                  "6. The result page shows advice, and the check is saved to history.",
        "code": [("detector.py", "analyze", None, 12)],
        "page": "how",
    },
    {
        "id": "tech",
        "questions": ["which technologies did you use", "tech stack", "which language", "what is flask",
                      "frontend and backend", "which libraries", "software requirements"],
        "say": "Python with Flask for the website, scikit-learn for the models, pandas and NumPy for data, SQLite "
               "for history, and plain HTML, CSS and JavaScript.",
        "answer": "- **Python 3**: the main language\n"
                  "- **Flask**: a small Python web framework that runs the website\n"
                  "- **scikit-learn**: the machine-learning models\n"
                  "- **pandas, NumPy**: handling data; **joblib**: saving the trained model\n"
                  "- **SQLite**: database built into Python\n"
                  "- **HTML, CSS, JavaScript**: the pages, with no outside libraries, so it works offline",
        "code": [("requirements.txt", None, None, 6)],
    },
    {
        "id": "database",
        "questions": ["which database", "what is sqlite", "what is stored in the database", "tables in database"],
        "say": "SQLite, built into Python. Two tables: checks and quiz attempts, in one file on the laptop.",
        "answer": "- `checks`: url, owner, verdict, risk, time\n"
                  "- `quiz_attempts`: name, score, total, time\n\n"
                  "The file is `instance/cybershield.db`. Nothing is sent anywhere. History can be cleared on the Dashboard.",
        "code": [("database.py", "init_db", None, 20)],
    },
    {
        "id": "pages",
        "questions": ["what pages are in the website", "modules of the project", "features of the website",
                      "what can the website do"],
        "say": "Check link (one or many), Learn, Quiz, Dashboard, How it works, this Ask page, and a JSON API.",
        "answer": "- **Check link**: one link, or up to 50 at once\n"
                  "- **Learn**: awareness lessons\n"
                  "- **Quiz**: 12 questions with explanations and a leaderboard\n"
                  "- **Dashboard**: history, quiz scores, model report\n"
                  "- **How it works**: the shortcut trap, results, confusion matrix, top clues\n"
                  "- **Ask**: this answer bot\n"
                  "- **/api/check**: a JSON API for a future browser extension",
    },
    {
        "id": "api",
        "questions": ["what is the api", "browser extension", "api check", "json api", "how can other apps use it"],
        "say": "/api/check takes a link as JSON and returns the full verdict, so a future browser extension or "
               "app can use CyberShield.",
        "answer": "Send `{\"url\": \"...\"}` to `/api/check` and it answers with the risk, verdict, real owner "
                  "and red flags as JSON. A browser extension using it is in our future scope.",
        "code": [("app.py", "api_check", None, 8)],
    },
    {
        "id": "learn",
        "questions": ["what is in the learn page", "awareness lessons", "what do you teach", "awareness part"],
        "say": "Lessons on finding the real owner, spelling tricks, the padlock myth, UPI, OTP and call scams, "
               "fake apps, spear phishing, safe habits and what to do if scammed.",
        "answer": "The Learn page covers: finding the real owner, spelling tricks, the padlock myth, UPI scams, "
                  "OTP and call scams, fake `.apk` apps, spear phishing, 6 safe habits, and what to do if scammed "
                  "(**1930**, **cybercrime.gov.in**).",
        "page": "learn",
    },
    {
        "id": "quiz",
        "questions": ["how does the quiz work", "quiz questions", "how many quiz questions", "leaderboard"],
        "say": "12 real-life questions. After submitting you see the right answers and why, and scores go to a "
               "leaderboard.",
        "answer": "The quiz has **12** questions about real scam situations. After you submit, each answer shows "
                  "whether you were right and **why**. Your score is saved for the Dashboard leaderboard.",
        "code": [("app.py", "quiz_submit", None, 14)],
        "page": "quiz",
    },
    {
        "id": "shieldy",
        "questions": ["who is shieldy", "what is the mascot", "why a mascot", "the robot character"],
        "say": "Shieldy is a small pixel-art mascot we drew ourselves. Click it and it does a trick and gives a "
               "cyber-safety tip.",
        "answer": "Shieldy sits on the check box, blinks, looks around, and does a trick when clicked, with a "
                  "safety tip. On the result page it reacts: happy for safe, unsure for suspicious, worried for "
                  "phishing. It's plain SVG, CSS and a little JavaScript, and stays still for people who turn off "
                  "animations.",
    },
    {
        "id": "tests",
        "questions": ["how did you test the project", "unit tests", "testing", "how many tests", "test cases"],
        "say": "36 automatic tests check link splitting, 12 real sites must be safe, 13 scam links must be phishing, "
               "short links suspicious, bad input rejected, all pages, quiz, API, security and the answer bot.",
        "answer": "Run with `.venv\\Scripts\\python.exe -m unittest discover -s tests`. They check:\n"
                  "- link splitting and the real owner\n"
                  "- 12 real sites → Looks safe; 13 scam links → Likely phishing; short links → Suspicious\n"
                  "- bad input is rejected, every page loads, quiz scoring, the API\n"
                  "- HTML injection is blocked, odd input never crashes the site, forms from other websites are blocked\n"
                  "- visitors on the public link can't see or clear the history and are rate-limited\n"
                  "- this answer bot matches questions correctly and its code samples exist\n\n"
                  "There are **36** tests in total.",
    },
    {
        "id": "security",
        "questions": ["is the website itself secure", "html injection", "xss", "can a link attack the website",
                      "are dangerous links clickable", "how secure is the website", "website security",
                      "can someone hack your website", "csrf", "sql injection", "clickjacking", "dns rebinding",
                      "what security measures did you take", "is the website hackable", "rate limit", "vulnerabilities",
                      "pip audit", "are the libraries safe"],
        "say": "It only runs on this laptop, and we attacked it ourselves with about 350 hostile inputs. It blocks CSRF, "
               "XSS, clickjacking, DNS rebinding and SQL injection, our libraries have no known vulnerabilities, "
               "and 12 automatic tests check the security.",
        "answer": "- **Only this laptop**: the server listens on `127.0.0.1`.\n"
                  "- **No crashes**: about 350 strange inputs were tried; the two crashes found were fixed and tested.\n"
                  "- **CSRF**: forms sent from another website are refused (we check the `Origin` header).\n"
                  "- **XSS**: everything typed is escaped, dangerous links are plain text, and a strict "
                  "Content-Security-Policy lets only our own script file run.\n"
                  "- **Clickjacking**: `X-Frame-Options: DENY`. **DNS rebinding**: only `127.0.0.1` / `localhost` is answered.\n"
                  "- **SQL injection**: the database uses `?` placeholders.\n"
                  "- **Libraries**: `pip-audit` found no known vulnerabilities in our 17 Python libraries.\n"
                  "- **Public link**: `share.ps1` adds visitor mode: nothing saved, no dashboard, and a rate limit.",
        "code": [("app.py", "security_checks", None, 12)],
    },
    {
        "id": "share",
        "questions": ["can others open the website", "how can my friend see the website", "public link",
                      "is it online", "share the website", "cloudflare tunnel", "share ps1", "visitor mode",
                      "is the website hosted", "can judges open it on their phone",
                      "can my friend open the website", "send the website link to a friend", "open it on another phone",
                      "can people outside use it"],
        "say": "Run share.ps1: Cloudflare's free tunnel gives a public HTTPS link while our laptop runs it. Visitors can "
               "check links, but nothing they do is saved and they can't see our dashboard.",
        "answer": "- `share.ps1` starts CyberShield in **visitor mode** on `127.0.0.1:5055` and runs Cloudflare's tunnel "
                  "(`tools\\cloudflared.exe`), which prints a random `https://….trycloudflare.com` link.\n"
                  "- The laptop is still not opened to the Wi-Fi: the tunnel connects out to Cloudflare.\n"
                  "- Visitors' links, questions and quiz scores are never saved; they can't see or clear the dashboard.\n"
                  "- Each visitor gets 20 checks a minute; too many shows a \"Slow down\" page.\n"
                  "- The link works only while the window is open and changes every time.\n"
                  "- Honest limit: a permanent website would need a cloud server.",
        "code": [("app.py", "is_visitor", None, 4)],
    },
    {
        "id": "limits",
        "questions": ["what are the limitations", "limitations of the project", "drawbacks", "disadvantages", "what can't it do", "weaknesses"],
        "say": "It can't fully catch scam pages on hacked real sites, doesn't read page content, has some false "
               "alarms, uses hand-made brand lists, and needs retraining.",
        "answer": "- Scam pages on **hacked real websites** have normal names.\n"
                  "- We never open the page, so we can't read its content.\n"
                  "- **False alarms**: 9% of popular real sites in the live test.\n"
                  "- The brand and official-site lists are hand-made.\n"
                  "- New tricks appear, so the model should be retrained with fresh data.",
    },
    {
        "id": "future",
        "questions": ["future scope", "future work", "future enhancements", "what will you add next", "improvements"],
        "say": "A browser extension using our API, page checks in a safe sandbox, live phishing feeds, a "
               "WhatsApp bot and lessons in Kannada and Hindi.",
        "answer": "- A **browser extension** that uses `/api/check` to warn before a page opens\n"
                  "- Page-content checks in a safe sandbox\n"
                  "- Auto-update with live phishing feeds, and a bigger official-site list\n"
                  "- WhatsApp/Telegram bot, lessons in Kannada and Hindi\n"
                  "- Tuning the thresholds on a validation set",
    },
    {
        "id": "india",
        "questions": ["is phishing a big problem in india", "how much money is lost", "statistics of cyber fraud",
                      "why is this project needed", "problem statement", "need for the project", "impact"],
        "say": "Home Ministry replies in Parliament put cyber-fraud losses in India at about ₹22,495 crore in 2025, "
               "from about 24 lakh complaints.",
        "answer": "- About **₹22,495 crore** lost to cyber fraud in 2025, from about **24 lakh** complaints "
                  "(Home Ministry replies in the Rajya Sabha).\n"
                  "- Senior citizens and women lost **₹7,769 crore** of that.\n"
                  "- Different reports count complaints differently, so say \"about 24 lakh\".",
    },
    {
        "id": "cases",
        "questions": ["real example of phishing", "real case", "human cost", "suicide loan apps", "real incident"],
        "say": "In Hingoli in 2025, a fake WhatsApp wedding card that was really an .apk app took about ₹1.9 lakh. "
               "Police have also linked illegal loan-app harassment to suicides.",
        "answer": "- **Hingoli, Maharashtra (2025)**: a government employee opened a WhatsApp \"wedding card\" that "
                  "was an `.apk` app; about ₹1.9 lakh was taken within hours.\n"
                  "- **Human cost**: Hyderabad police tied illegal loan apps to three deaths in 2020.\n"
                  "- Helplines: **1930** for cyber fraud, **Tele-MANAS 14416** for mental-health support.",
    },
    {
        "id": "scammed",
        "questions": ["what to do if scammed", "i lost money", "cyber crime helpline", "how to report fraud", "1930"],
        "say": "Call 1930 or report at cybercrime.gov.in at once, and call your bank.",
        "answer": "- Call **1930** (India's cyber fraud helpline) or go to **cybercrime.gov.in** immediately.\n"
                  "- Call your bank to block the card or account.\n"
                  "- Change passwords and turn on two-factor authentication.",
        "page": "learn",
    },
    {
        "id": "run",
        "questions": ["how to run the project", "how to start the app", "how to open the website", "demo steps"],
        "say": "Open PowerShell in the project folder and run powershell -ExecutionPolicy Bypass -File .\\run.ps1. "
               "The browser opens at 127.0.0.1:5000.",
        "answer": "1. Open PowerShell in the project folder.\n"
                  "2. Run `powershell -ExecutionPolicy Bypass -File .\\run.ps1`\n"
                  "3. The browser opens at http://127.0.0.1:5000. Press Ctrl+C in that window to stop it.",
    },
    {
        "id": "retrain",
        "questions": ["how to retrain the model", "how was the model trained", "train.py", "how long does training take",
                      "where is the model saved"],
        "say": "train.py loads the dataset, cleans it, splits it, builds the features, trains both models, tests "
               "them and saves the model and metrics.json.",
        "answer": "`train.py` does 6 steps: load the dataset, clean it, split 80/20 by owner, turn names into "
                  "numbers, train both models, then test and save. The model goes to "
                  "`models/cybershield_model.joblib` and the scores to `models/metrics.json`.",
        "code": [("train.py", "main", "print(\"1/6", 4)],
    },
    {
        "id": "ml",
        "questions": ["what is machine learning", "what is ai", "what is artificial intelligence", "how does the model learn",
                      "what is training"],
        "say": "Machine learning means the computer learns patterns from many labelled examples instead of us "
               "writing every rule by hand.",
        "answer": "We showed the computer **176,594** website names, each marked \"real\" or \"phishing\". It "
                  "found the patterns that separate them. Then we tested it on **42,442** names it had never seen "
                  "to check it really learned, not memorised.",
    },
    {
        "id": "team",
        "questions": ["who made this project", "team members", "who is the guide", "which college"],
        "say": "Shashanth S, Nikith HR, Pavan B and Saikiran R, Dept of CSE, C Byregowda Institute of Technology, "
               "guided by Prof. Sumarani H.",
        "answer": "- **Team**: Shashanth S, Nikith HR, Pavan B, Saikiran R\n"
                  "- **Guide**: Prof. Sumarani H\n"
                  "- **College**: C Byregowda Institute of Technology, Kolar · Dept of CSE · VTU",
    },
    {
        "id": "bot",
        "questions": ["how does this chat bot work", "is this ai", "does the bot hallucinate", "is this chatgpt",
                      "how do you answer questions", "ask page", "how does the ask bot understand questions",
                      "how does ask cybershield find the answer", "cosine similarity", "how does the chatbot match questions"],
        "say": "It's an offline answer bot: it matches your question to checked answers with TF-IDF and never "
               "writes new facts, so it can't make things up.",
        "answer": "- About 85 answers were written and checked against EXPLAIN.md and the code.\n"
                  "- Your question is compared with example questions using **TF-IDF letter patterns**, the same "
                  "idea as our Logistic Regression model, so small typos still match.\n"
                  "- If nothing is close enough (score below 30%), it says it doesn't know.\n"
                  "- Code samples are read live from our files.\n"
                  "- No internet, no API key, nothing saved.",
        "code": [("assistant.py", "ask", None, 14)],
    },
    {
        "id": "files_flow",
        "questions": ["which file talks to which", "how do the files connect", "what does each file do",
                      "explain the project files", "file structure", "which file does what", "main files"],
        "say": "app.py receives the link, detector.py decides, url_tools.py splits the link, the saved model file "
               "gives the ML score, database.py saves it, and result.html shows it.",
        "answer": "1. **app.py**: the website. `check()` receives the link from the page.\n"
                  "2. **detector.py**: the brain. `analyze()` makes the verdict.\n"
                  "3. **url_tools.py**: splits the link and finds the real owner.\n"
                  "4. **models/cybershield_model.joblib**: the 2 trained models, made once by **train.py**.\n"
                  "5. **database.py**: saves the check in SQLite.\n"
                  "6. **templates/result.html**: the page that shows the verdict.",
        "code": [("app.py", "check", None, 8)],
    },
    {
        "id": "http_methods",
        "questions": ["what is get and post", "get vs post", "difference between get and post", "http methods",
                      "what is http", "what is a request"],
        "say": "GET asks for a page, like opening the home page. POST sends data, like submitting the link form.",
        "answer": "- **HTTP** is how the browser and the Flask server talk.\n"
                  "- **GET**: asks for a page (opening /, /learn, /quiz).\n"
                  "- **POST**: sends data (the link form to /check, quiz answers, /api/check).\n"
                  "- The server replies with an HTML page or JSON.",
    },
    {
        "id": "localhost",
        "questions": ["what is 127.0.0.1", "what is localhost", "what is port 5000", "why 127.0.0.1",
                      "what is a port", "which address does it run on"],
        "say": "127.0.0.1 means this computer itself, so only our laptop can open the site. 5000 is the port "
               "number Flask listens on.",
        "answer": "- **127.0.0.1** (localhost) = this computer. Other devices on the Wi-Fi cannot open it.\n"
                  "- **Port 5000** = the door number Flask listens on (like a room number in a building).\n"
                  "- So the site is at http://127.0.0.1:5000.",
    },
    {
        "id": "queue",
        "questions": ["do you use a queue", "is there a queue", "how are many requests handled",
                      "what if two people use it at the same time", "concurrency", "threads"],
        "say": "No queue is needed: each request is handled straight away in its own thread, and a check takes "
               "only milliseconds.",
        "answer": "- There is **no message queue**. Flask's server handles each request in its own thread.\n"
                  "- A link check takes a few milliseconds, so requests never pile up.\n"
                  "- SQLite safely handles the small number of saves.\n"
                  "- When the site is shared, visitors are also rate-limited (20 checks a minute each).",
    },
    {
        "id": "predict_proba",
        "questions": ["what does predict_proba mean", "what is predict proba", "how does the model give a probability",
                      "what is the probability", "what does the model output"],
        "say": "predict_proba gives the probability, from 0 to 1, that the website is phishing.",
        "answer": "- Each model returns two numbers: chance of *real* and chance of *phishing*. We take the second.\n"
                  "- Example: 0.84 means the model thinks it is 84% likely to be phishing.\n"
                  "- The two models' probabilities are averaged, then combined with the rules.",
        "code": [("detector.py", "ml_score", None, 8)],
    },
    {
        "id": "tools",
        "questions": ["which tools did you use", "which software did you use", "which programs did you use",
                      "which ide did you use", "which editor", "did you use ai", "did you use chatgpt or claude"],
        "say": "Python, Flask and scikit-learn for the project, Antigravity / VS Code as the editor, and Claude, an AI "
               "assistant, helped write the code and slides.",
        "answer": "- **Language:** Python 3.13, plus HTML, CSS and JavaScript.\n"
                  "- **Libraries:** Flask (website), scikit-learn (ML), pandas and NumPy (data), SQLite (database).\n"
                  "- **Editor:** Antigravity / VS Code to open, run and test the project.\n"
                  "- **AI help:** Claude, an AI assistant, helped write the code and the slides. The team tested "
                  "the project and studied how every part works.",
    },
    {
        "id": "sql_queries",
        "questions": ["which sql queries do you use", "what queries are used", "show the sql", "what tables are there",
                      "database tables", "sql commands"],
        "say": "Two tables, checks and quiz_attempts. INSERT saves a check, SELECT with GROUP BY makes the dashboard, "
               "and DELETE clears history.",
        "answer": "- Tables: **checks** and **quiz_attempts**.\n"
                  "- `INSERT INTO checks (url, owner, verdict, risk) VALUES (?, ?, ?, ?)`: save a check.\n"
                  "- `SELECT verdict, COUNT(*) FROM checks GROUP BY verdict`: dashboard totals.\n"
                  "- `SELECT ... ORDER BY id DESC LIMIT 15`: recent checks.\n"
                  "- `DELETE FROM checks`: clear history.\n"
                  "- The `?` placeholders stop SQL injection.",
        "code": [("database.py", "stats", None, 12)],
    },
    {
        "id": "model_file",
        "questions": ["is the model loaded on every check", "how big is the model file", "where is the model saved",
                      "what is joblib", "model file size", "how is the model saved",
                      "what is lru_cache", "what is @lru_cache", "what is caching"],
        "say": "train.py saves both models in models/cybershield_model.joblib, about 34 MB. It is loaded once and kept "
               "in memory, so each check takes milliseconds.",
        "answer": "- File: `models/cybershield_model.joblib` (about 34 MB).\n"
                  "- **joblib** saves and loads Python objects such as trained models.\n"
                  "- `load_model()` has `@lru_cache`, so it is loaded only once and then reused.",
        "code": [("detector.py", "load_model", None, 5)],
    },
    {
        "id": "overfitting",
        "questions": ["what is overfitting", "is your model overfitting", "how do you know it is not overfitting",
                      "underfitting", "does the model memorise"],
        "say": "Overfitting is when a model memorises the training data and fails on new data. We tested on 42,442 "
               "websites it never saw, and on live links, so we know it works on new data.",
        "answer": "- **Overfitting** = memorising instead of learning.\n"
                  "- We test on websites from owners that were **never in training**.\n"
                  "- Random Forest uses `min_samples_leaf=3` and Logistic Regression uses regularisation (C=4.0) "
                  "to avoid memorising.\n"
                  "- The live test (97% of 299 scam links) confirms it works on brand-new links.",
    },
    {
        "id": "venv",
        "questions": ["what is a virtual environment", "what is venv", "what is .venv", "why venv",
                      "what is requirements.txt", "which libraries are installed"],
        "say": "A virtual environment is a private folder with this project's Python libraries, so they don't clash "
               "with other projects.",
        "answer": "- `.venv` holds the exact libraries listed in `requirements.txt`: Flask, scikit-learn, pandas, "
                  "NumPy and joblib.\n"
                  "- `run.ps1` creates it the first time and starts the site with it.",
    },
    {
        "id": "loc",
        "questions": ["how many lines of code", "how big is the code", "how many files", "size of the project"],
        "say": "About 2,000 lines of Python in the main files, plus the HTML pages, CSS and JavaScript.",
        "answer": "- Main Python files: app.py, detector.py, url_tools.py, train.py, database.py, assistant.py.\n"
                  "- assistant.py is the biggest because it holds all the checked answers.\n"
                  "- Plus 10 HTML templates, one CSS file, one JavaScript file and 36 automatic tests.",
    },
    {
        "id": "sandbox",
        "questions": ["what is a sandbox", "page content check", "why not open the page", "why don't you open the link"],
        "say": "A sandbox is a sealed safe space where a page can be opened without harming the real computer. "
               "Checking page content there is a future step.",
        "answer": "- Today CyberShield **never opens the link**, so malware or a fake page can't reach the user.\n"
                  "- The downside: it can't read the page content (so hacked real sites can be missed).\n"
                  "- Future: open pages inside a **sandbox** to look for login forms and fake logos.",
    },
    {
        "id": "fonts",
        "questions": ["which font is used", "what font is used in the presentation", "font of the website",
                      "what colours are used", "design of the website"],
        "say": "Headings use Fraunces, a serif font, and body text uses Inter, a sans-serif font, on both the "
               "website and the slides.",
        "answer": "- **Fraunces** for headings and **Inter** for body text.\n"
                  "- The font files are stored locally in `static/fonts`, so no internet is needed.\n"
                  "- Main colours: indigo blue, coral orange and dark navy on an off-white background.",
    },
    {
        "id": "analyze_fn",
        "questions": ["explain the analyze function", "what does analyze do", "main function of detector",
                      "explain detector.py", "what does detector.py do"],
        "say": "analyze() is the main function: it checks the input, splits the link, gets the two ML scores, runs "
               "the 18 rules, combines them into one risk score and picks the verdict.",
        "answer": "1. Rejects empty, too long or invalid input.\n"
                  "2. `split_url()` gives the parts and the real owner.\n"
                  "3. `ml_score()` gives the Random Forest and Logistic Regression scores.\n"
                  "4. `red_flags()` runs the 18 rules.\n"
                  "5. Combines everything: `risk = 1 − (1 − 0.9 × p_ml) × (1 − rule_score)`.\n"
                  "6. Picks Looks safe / Suspicious / Likely phishing, with advice.",
        "code": [("detector.py", "analyze", None, 16)],
    },
    {
        "id": "app_py",
        "questions": ["what does app.py do", "explain app.py", "what is in app.py", "flask app file",
                      "what are the routes", "list the pages in code"],
        "say": "app.py is the website: it defines every page (route), reads the forms, calls the detector, saves "
               "results and adds the security checks.",
        "answer": "- Routes: `/` home, `/check`, `/bulk`, `/learn`, `/quiz`, `/dashboard`, `/how`, `/ask`, "
                  "`/api/check`, `/api/ask`.\n"
                  "- `security_checks()` runs before every request (address check, CSRF, visitor rate limit).\n"
                  "- `security_headers()` adds Content-Security-Policy and other headers to every reply.",
        "code": [("app.py", None, '@app.post("/check")', 8)],
    },
    {
        "id": "flask_route",
        "questions": ["what is @app.post", "what is @app.get", "what is a route", "what is a decorator",
                      "what is request.form", "how does flask get the link", "how do you read the form"],
        "say": "@app.post(\"/check\") tells Flask: when the browser sends a form to /check, run this function. "
               "request.form reads the link the user typed.",
        "answer": "- `@app.post(...)` / `@app.get(...)` are **decorators** that connect a web address to a Python "
                  "function.\n"
                  "- `request.form.get(\"url\", \"\")` reads the text box called `url` from the submitted form.\n"
                  "- The function returns a page with `render_template(...)`.",
        "code": [("app.py", None, '@app.post("/check")', 8)],
    },
    {
        "id": "templates",
        "questions": ["what is render_template", "what is jinja", "what are templates", "how are html pages made",
                      "how does the result page show the verdict", "what is {{ }} in html"],
        "say": "render_template fills an HTML page with our data. Jinja is the template language: {{ r.verdict }} is "
               "replaced with the real verdict, and it escapes text so nobody can inject code.",
        "answer": "- Pages live in `templates/` (index.html, result.html, quiz.html …).\n"
                  "- `render_template(\"result.html\", r=result)` sends the result to the page.\n"
                  "- In result.html, `{{ r.verdict }}` and `{{ r.risk }}` show the verdict and risk.\n"
                  "- Jinja escapes everything automatically, which blocks HTML injection.",
        "code": [("templates/result.html", None, "{{ r.verdict }}", 1), ("app.py", None, '@app.post("/check")', 8)],
    },
    {
        "id": "np_prod",
        "questions": ["what is np.prod", "what is numpy prod", "explain the rule_score code",
                      "how are rule weights combined", "explain line 227", "explain the risk code"],
        "say": "np.prod multiplies a list of numbers. We multiply (1 − weight) of every red flag, so each flag adds "
               "risk but the score never goes above 100%.",
        "answer": "- Example: two flags with weights 0.40 and 0.20 → 1 − (0.60 × 0.80) = **0.52**.\n"
                  "- Then the model and the rules are combined the same way: "
                  "`risk = 1 − (1 − 0.9 × p_ml) × (1 − rule_score)`.",
        "code": [("detector.py", "analyze", "# Each red flag adds risk", 4)],
    },
    {
        "id": "rf_params",
        "questions": ["what is min_samples_leaf", "what is random_state", "what is random_state 42", "what is n_jobs",
                      "random forest parameters", "why min samples leaf 3"],
        "say": "n_estimators=120 is the number of trees, min_samples_leaf=3 stops trees from memorising single "
               "examples, n_jobs=-1 uses all CPU cores, and random_state=42 makes results repeatable.",
        "answer": "- **n_estimators=120**: 120 decision trees vote.\n"
                  "- **min_samples_leaf=3**: every leaf must cover at least 3 websites (less overfitting).\n"
                  "- **n_jobs=-1**: train on all CPU cores, faster.\n"
                  "- **random_state=42**: the same random choices every run, so results can be repeated.",
        "code": [("train.py", None, "rf = RandomForestClassifier", 3)],
    },
    {
        "id": "tfidf_params",
        "questions": ["what is char_wb", "what is ngram range", "what is ngram_range", "what is sublinear_tf",
                      "what is max_features", "tfidf parameters", "what is max_iter"],
        "say": "char_wb makes letter chunks inside words, ngram_range=(2, 5) means chunks of 2 to 5 letters, "
               "max_features keeps the 150,000 most useful chunks, and sublinear_tf softens repeated chunks.",
        "answer": "- **analyzer=\"char_wb\"**: chunks of letters, kept inside word boundaries.\n"
                  "- **ngram_range=(2, 5)**: e.g. `pa`, `pay`, `payp`, `paypa`.\n"
                  "- **max_features=150_000**: keep the 150,000 most common chunks.\n"
                  "- **sublinear_tf=True**: a chunk seen 10 times doesn't count 10× as much.\n"
                  "- **LogisticRegression(max_iter=3000, C=4.0)**: up to 3000 learning steps; C controls how "
                  "strictly it avoids overfitting.",
        "code": [("train.py", None, "tfidf = TfidfVectorizer", 5)],
    },
    {
        "id": "fit",
        "questions": ["what does fit mean", "what is fit", "what is fit_transform", "what is transform",
                      "what is training in code", "how does the model learn in code"],
        "say": "fit() is the learning step: the model looks at the training examples and their answers. "
               "transform() turns new text into numbers using what was learned.",
        "answer": "- `rf.fit(X_train, y_train)`: Random Forest learns from features + labels.\n"
                  "- `tfidf.fit_transform(...)`: learns the letter chunks and converts training names to numbers.\n"
                  "- `tfidf.transform(...)`: converts test names with the same chunks.\n"
                  "- `predict_proba(...)`: gives the phishing probability for new websites.",
        "code": [("train.py", None, "rf.fit(X_train, y_train)", 10)],
    },
    {
        "id": "app_js",
        "questions": ["what does app.js do", "explain the javascript", "what is in app.js", "how does shieldy work in code",
                      "what is fetch", "how does the chat page get answers"],
        "say": "app.js adds the interactive parts: the Many-links tab, example buttons, Shieldy's reactions and the "
               "Ask chat, which sends the question to /api/ask with fetch() and shows the answer.",
        "answer": "- **fetch()** sends the question to `/api/ask` as JSON and waits for the reply.\n"
                  "- `window.shieldy.react(...)` makes Shieldy think, jump or look unsure.\n"
                  "- Also: confirm box before clearing history, tabs on the home page, example link buttons.\n"
                  "- The site still works without JavaScript (plain forms).",
        "code": [("static/app.js", None, 'const res = await fetch("/api/ask"', 2)],
    },
    {
        "id": "bad_input",
        "questions": ["what happens if i type rubbish", "what if the link is invalid", "what if i enter wrong input",
                      "empty link", "invalid url", "does it crash"],
        "say": "It shows a friendly message like “That doesn't look like a web address”. It never crashes.",
        "answer": "- Empty, invalid or very long links (over 2000 characters) are rejected with a clear message.\n"
                  "- About 350 strange and hostile inputs were tested, and none of them crashes the site.",
        "code": [("detector.py", "analyze", None, 14)],
    },
]

SYNONYMS = {
    "wt": "what", "wat": "what", "whats": "what is", "u": "you", "ur": "your", "y": "why", "r": "are",
    "algo": "algorithm", "algos": "algorithms", "algorithem": "algorithm", "algoritm": "algorithm",
    "ml": "machine learning", "rf": "random forest", "lr": "logistic regression",
    "accu": "accuracy", "acc": "accuracy", "acuracy": "accuracy", "accurecy": "accuracy", "accuray": "accuracy", "db": "database", "proj": "project", "pls": "", "plz": "",
}


# Filler words carry no topic, so they are ignored when matching.
STOP = set("""what whats is are was were be been the a an of to in on for it its this that these those do does did
you your we our us i me my how who which whom tell please can could would will shall and or with about by from at
so there here explain describe give show much many used use using simply briefly kindly know want""".split())


def normalize(text):
    words = re.findall(r"[a-z0-9.\-₹]+", (text or "").lower())
    words = " ".join(SYNONYMS.get(w, w) for w in words).split()
    topic = [w for w in words if w not in STOP]
    return " ".join(topic or words)


@lru_cache(maxsize=1)
def _index():
    docs, owners = [], []
    for i, e in enumerate(KB):
        for q in e["questions"]:
            docs.append(normalize(q))
            owners.append(i)
    chars = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True).fit(docs)
    words = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), sublinear_tf=True,
                            token_pattern=r"[a-z0-9.\-]+").fit(docs)
    return chars, words, chars.transform(docs), words.transform(docs), owners


def _scores(question):
    chars, words, C, W, owners = _index()
    q = normalize(question)
    c = cosine_similarity(chars.transform([q]), C)[0]
    w = cosine_similarity(words.transform([q]), W)[0]
    best = {}
    for ci, wi, i in zip(c, w, owners):
        # Needs a shared topic word, or very close spelling (to forgive typos).
        s = 0.5 * ci + 0.5 * wi if (wi >= 0.15 or ci >= 0.60) else 0.0
        best[i] = max(best.get(i, 0.0), float(s))
    return sorted(best.items(), key=lambda kv: kv[1], reverse=True)


@lru_cache(maxsize=64)
def _source(file):
    return (ROOT / file).read_text(encoding="utf-8").splitlines()


def code_snippet(file, name=None, start=None, max_lines=10):
    """Read real lines from our own file. Returns (first line number, text) or None."""
    lines = _source(file)
    lo, hi = 1, len(lines)
    if name:
        tree = ast.parse("\n".join(lines))
        for node in tree.body:
            names = [node.name] if isinstance(node, (ast.FunctionDef, ast.ClassDef)) else \
                [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)]
            if name in names:
                lo, hi = node.lineno, node.end_lineno
                break
        else:
            return None
    if start:
        for n in range(lo, hi + 1):
            if start in lines[n - 1]:
                lo = n
                break
        else:
            return None
    hi = min(hi, lo + max_lines - 1)
    block = lines[lo - 1:hi]
    indent = min((len(l) - len(l.lstrip()) for l in block if l.strip()), default=0)
    return lo, "\n".join(l[indent:] for l in block)


def to_html(text):
    """Tiny safe formatter: **bold**, `code`, '- ' bullets, '1. ' steps, blank line = new paragraph."""
    out, items, kind = [], [], None

    def flush():
        nonlocal items, kind
        if items:
            out.append(f"<{kind}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{kind}>")
        items, kind = [], None

    def inline(s):
        s = str(escape(s))
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)

    for para in text.split("\n"):
        line = para.strip()
        m = re.match(r"^(- |\d+\. )(.*)", line)
        if m:
            k = "ul" if m.group(1) == "- " else "ol"
            if kind and kind != k:
                flush()
            kind = k
            items.append(inline(m.group(2)))
            continue
        flush()
        if line:
            out.append(f"<p>{inline(line)}</p>")
    flush()
    return Markup("".join(out))


def ask(question):
    """Main function: question text in, checked answer (or an honest "I don't know") out."""
    question = (question or "").strip()[:MAX_QUESTION]
    if not normalize(question):
        return {"ok": False, "error": "Please type a question."}
    ranked = _scores(question)
    best_i, best = ranked[0]
    related = [KB[i]["questions"][0].capitalize() + "?" for i, s in ranked[1:4] if s >= 0.15]
    if best < MIN_SCORE:
        return {"ok": True, "found": False, "question": question, "score": round(best, 2),
                "related": related or STARTERS[:4]}
    e = KB[best_i]
    code = []
    for file, name, start, n in e.get("code", []):
        snip = code_snippet(file, name, start, n)
        if snip:
            code.append({"file": file, "line": snip[0], "text": snip[1]})
    return {"ok": True, "found": True, "id": e["id"], "question": question,
            "title": e["questions"][0].capitalize() + "?", "say": e["say"],
            "answer_html": str(to_html(e["answer"])), "code": code, "page": e.get("page"),
            "score": round(best, 2), "related": related}


STARTERS = ["Which algorithm did you use?", "Why is your accuracy 88% and not 99%?",
            "How is the risk score calculated?", "What are the 18 rules?",
            "Is user data safe?", "What are the limitations?"]
```

## FILE: database.py
_Saves check history in a small SQLite database file_

```python
"""
database.py - saves check history and quiz scores in a small local file.

Uses SQLite, which is built into Python. The file is instance/cybershield.db
on this laptop only. Nothing is sent anywhere.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent / "instance" / "cybershield.db"


@contextmanager
def connect():
    """Open the database, save changes, and always close it afterwards."""
    DB_PATH.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db():
    with connect() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS checks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                url        TEXT NOT NULL,
                owner      TEXT,
                verdict    TEXT NOT NULL,
                risk       INTEGER NOT NULL,
                created_at TEXT DEFAULT (datetime('now', 'localtime'))
            );
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                name       TEXT,
                score      INTEGER NOT NULL,
                total      INTEGER NOT NULL,
                created_at TEXT DEFAULT (datetime('now', 'localtime'))
            );
        """)


def save_check(result):
    with connect() as con:
        con.execute("INSERT INTO checks (url, owner, verdict, risk) VALUES (?, ?, ?, ?)",
                    (result["url"][:2000], result["owner"], result["verdict"], result["risk"]))


def save_quiz(name, score, total):
    with connect() as con:
        con.execute("INSERT INTO quiz_attempts (name, score, total) VALUES (?, ?, ?)",
                    ((name or "Anonymous")[:40], score, total))


def stats():
    with connect() as con:
        by_verdict = {r["verdict"]: r["n"] for r in con.execute(
            "SELECT verdict, COUNT(*) AS n FROM checks GROUP BY verdict")}
        recent = [dict(r) for r in con.execute(
            "SELECT url, owner, verdict, risk, created_at FROM checks ORDER BY id DESC LIMIT 15")]
        q = con.execute("SELECT COUNT(*) AS n, AVG(100.0 * score / total) AS avg FROM quiz_attempts").fetchone()
        top = [dict(r) for r in con.execute(
            "SELECT name, score, total, created_at FROM quiz_attempts "
            "ORDER BY 1.0 * score / total DESC, id ASC LIMIT 5")]
    return {
        "total": sum(by_verdict.values()),
        "by_verdict": by_verdict,
        "recent": recent,
        "quiz_count": q["n"],
        "quiz_avg": round(q["avg"] or 0),
        "quiz_top": top,
    }


def clear_history():
    with connect() as con:
        con.execute("DELETE FROM checks")
        con.execute("DELETE FROM quiz_attempts")
```

## FILE: quiz_data.py
_The 12 quiz questions and answers_

```python
"""
quiz_data.py - questions for the cybersecurity awareness quiz.

Each question: the question text, the choices, the index of the right answer,
and an explanation shown after the quiz.
"""

QUESTIONS = [
    {
        "q": "Which of these links really belongs to State Bank of India?",
        "choices": ["sbi.co.in.kyc-update.com", "onlinesbi.sbi", "sbi-online-verify.xyz", "www-sbi.co.in.net"],
        "answer": 1,
        "why": "Read the name just before the first single '/'. Only 'onlinesbi.sbi' is owned by SBI. "
               "In the others the real owner is kyc-update.com, sbi-online-verify.xyz and co.in.net.",
    },
    {
        "q": "A link shows a padlock (https). What does that prove?",
        "choices": ["The site is safe and genuine", "The connection is encrypted, nothing more",
                    "The government has verified it", "It cannot have viruses"],
        "answer": 1,
        "why": "https only means the data is scrambled on the way. Most phishing sites today also have https.",
    },
    {
        "q": "You get an SMS: 'Your electricity will be cut tonight. Call 98xxxxxx01 now.' What should you do?",
        "choices": ["Call the number quickly", "Pay using the link in the SMS",
                    "Ignore the SMS and check on the official app or office", "Forward it to friends"],
        "answer": 2,
        "why": "Urgency and fear are classic tricks. Real companies don't threaten you by SMS from a personal number.",
    },
    {
        "q": "Someone on WhatsApp says they sent you money and asks you to 'enter UPI PIN to receive'. This is:",
        "choices": ["Normal - you need a PIN to receive money", "A scam - a UPI PIN is only needed to SEND money",
                    "Safe if the amount is small", "Safe if they are on your contacts"],
        "answer": 1,
        "why": "You never need your UPI PIN or to scan a QR code to RECEIVE money. Entering it sends money out.",
    },
    {
        "q": "What does 'https://www.google.com@login-check.ru' actually open?",
        "choices": ["google.com", "login-check.ru", "Both sites", "Nothing, it is broken"],
        "answer": 1,
        "why": "Browsers ignore everything before '@' in the address. The real site is login-check.ru.",
    },
    {
        "q": "Which link is most likely a typosquatting (spelling trick) site?",
        "choices": ["amazon.in", "flipkart.com", "paypa1.com", "github.com"],
        "answer": 2,
        "why": "'paypa1' uses the number 1 instead of the letter l to look like 'paypal'.",
    },
    {
        "q": "A bank 'officer' calls and asks for the OTP to 'stop a wrong transaction'. You should:",
        "choices": ["Share it - they are from the bank", "Share only half of it",
                    "Never share it; hang up and call the number on your card", "Share it if they know your name"],
        "answer": 2,
        "why": "No bank, police or company will ever ask for your OTP. Scammers often know your name and bank already.",
    },
    {
        "q": "An email from 'HR' says 'download Salary_Revision.apk to see your hike'. What is the risk?",
        "choices": ["None, it is an HR file", "An .apk is an app that can read your SMS/OTPs and steal money",
                    "It will only use mobile data", "It is risky only on iPhones"],
        "answer": 1,
        "why": "Fake .apk apps are one of the biggest fraud methods in India. Install apps only from Play Store / App Store.",
    },
    {
        "q": "Which is the strongest password?",
        "choices": ["Sai@2004", "password123", "Blue-Tiger-Rain-Lamp-72", "qwerty!@#"],
        "answer": 2,
        "why": "Long passphrases of random words are strong and easy to remember. Names and birth years are guessed first.",
    },
    {
        "q": "What does two-factor authentication (2FA) do?",
        "choices": ["Makes your password twice as long", "Needs a second proof (like an app code) besides the password",
                    "Logs you in on two devices", "Backs up your account"],
        "answer": 1,
        "why": "Even if someone steals your password, they still need your phone or authenticator code.",
    },
    {
        "q": "You scanned a QR code on a parking meter and it opened a payment page. What should you check first?",
        "choices": ["The colour of the page", "The website address that opened",
                    "Nothing, QR codes are always safe", "Your phone battery"],
        "answer": 1,
        "why": "Scammers stick fake QR codes over real ones ('quishing'). Always read the address before paying.",
    },
    {
        "q": "You lost money to an online fraud in India. What is the right first step?",
        "choices": ["Wait a week to see if it comes back", "Call 1930 or report at cybercrime.gov.in immediately",
                    "Post about it on social media", "Reply to the scammer"],
        "answer": 1,
        "why": "1930 is the national cyber fraud helpline. Reporting within the first hours gives the best chance to freeze the money.",
    },
]
```

## FILE: full_link_test.py
_The live test on real scam links and popular real sites_

```python
"""Full-system test on links the models never saw.

Runs the same check the website uses (ML models + 18 expert rules + final verdict)
on:
  - current phishing links from the OpenPhish community feed (a plain-text list), and
  - well-known real websites from the Tranco top-sites list.

Any website name that appears anywhere in the PhiUSIIL training dataset is left out,
so every test link is new to the system. Links are only read as text: nothing is opened.

Usage (from the project folder):
  .venv\\Scripts\\python.exe full_link_test.py <openphish feed.txt> <tranco top-1m.csv.zip> [real-site count]
"""
import csv
import io
import json
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

import pandas as pd

from detector import analyze, PHISHING_LIMIT, SAFE_LIMIT
from url_tools import TRUSTED_DOMAINS, split_url
from train import DATA, get_host

ROOT = Path(__file__).parent
OUT = ROOT / "models" / "full_link_test.json"


def main():
    feed_path, tranco_path = Path(sys.argv[1]), Path(sys.argv[2])
    n_real = int(sys.argv[3]) if len(sys.argv) > 3 else 1000

    print("1/4 Reading website names in the training dataset ...")
    df = pd.read_csv(DATA, usecols=["URL"], encoding_errors="replace")
    seen = set(df["URL"].map(get_host))
    seen.discard("")
    print(f"    {len(seen):,} website names to leave out")

    print("2/4 Reading the phishing feed (as text only) ...")
    raw = [l.strip() for l in feed_path.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    phish, skipped_seen = [], 0
    for url in dict.fromkeys(raw):           # remove exact duplicates, keep order
        host = get_host(url)
        if not host:
            continue
        if host in seen:
            skipped_seen += 1
            continue
        phish.append(url)
    print(f"    {len(raw)} links in feed, {skipped_seen} already in the dataset, {len(phish)} tested")

    print("3/4 Reading the top-sites list ...")
    with zipfile.ZipFile(tranco_path) as z:
        name = [n for n in z.namelist() if n.endswith(".csv")][0]
        rows = csv.reader(io.TextIOWrapper(z.open(name), encoding="utf-8"))
        real, skipped_real = [], 0
        for rank, domain in rows:
            host = get_host(domain)
            if not host or host in seen:
                skipped_real += 1
                continue
            real.append((int(rank), "https://" + domain + "/"))
            if len(real) >= n_real:
                break
    print(f"    took the top {len(real)} real sites not in the dataset (skipped {skipped_real} that were)")

    print("4/4 Checking every link ...")
    t0 = time.time()

    def run(urls):
        out = []
        for u in urls:
            r = analyze(u)
            if r.get("ok"):
                out.append({"url": u, "verdict": r["verdict"], "risk": r["risk"],
                            "ml": r["ml_score"], "rules": r["rule_score"],
                            "owner": r["owner"], "trusted": r["trusted"],
                            "flags": [f["title"] for f in r["flags"]][:3]})
        return out

    pr = run(phish)
    rr = run([u for _, u in real])
    secs = round(time.time() - t0, 1)

    pv, rv = Counter(x["verdict"] for x in pr), Counter(x["verdict"] for x in rr)
    n_p, n_r = len(pr), len(rr)
    caught = pv["Likely phishing"]
    warned = caught + pv["Suspicious"]
    false_alarm_strict = rv["Likely phishing"]
    false_alarm_any = false_alarm_strict + rv["Suspicious"]
    real_trusted = sum(1 for x in rr if x["trusted"])
    real_untrusted = [x for x in rr if not x["trusted"]]
    fa_untrusted = sum(1 for x in real_untrusted if x["verdict"] != "Looks safe")

    pct = lambda a, b: round(100 * a / b, 1) if b else 0.0
    result = {
        "date": time.strftime("%Y-%m-%d"),
        "phishing_source": "OpenPhish community feed (openphish.com/feed.txt)",
        "real_source": "Tranco top sites list (tranco-list.eu), tested as https://<site>/",
        "left_out_because_in_training_data": {"phishing": skipped_seen, "real": skipped_real},
        "phishing_tested": n_p,
        "phishing_verdicts": dict(pv),
        "caught_pct": pct(caught, n_p),
        "warned_pct": pct(warned, n_p),
        "missed": n_p - warned,
        "real_tested": n_r,
        "real_verdicts": dict(rv),
        "false_alarm_phishing_pct": pct(false_alarm_strict, n_r),
        "false_alarm_any_warning_pct": pct(false_alarm_any, n_r),
        "real_on_official_list": real_trusted,
        "false_alarm_any_warning_pct_not_on_official_list": pct(fa_untrusted, len(real_untrusted)),
        "thresholds": {"safe_below": SAFE_LIMIT, "phishing_from": PHISHING_LIMIT},
        "seconds": secs,
        "examples_missed": [x for x in pr if x["verdict"] == "Looks safe"][:15],
        "examples_false_alarm": [x for x in rr if x["verdict"] == "Likely phishing"][:15],
    }
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    print()
    print(f"Phishing links tested: {n_p}  ->  {dict(pv)}")
    print(f"  Caught (Likely phishing): {result['caught_pct']}%   Warned (phishing or suspicious): {result['warned_pct']}%")
    print(f"Real sites tested: {n_r}  ->  {dict(rv)}")
    print(f"  Wrongly called phishing: {result['false_alarm_phishing_pct']}%   Any warning: {result['false_alarm_any_warning_pct']}%")
    print(f"  ({real_trusted} real sites were on our official list; any-warning rate on the rest: "
          f"{result['false_alarm_any_warning_pct_not_on_official_list']}%)")
    print(f"Saved to {OUT}  ({secs}s)")


if __name__ == "__main__":
    main()
```

## FILE: models/metrics.json
_Test scores saved by train.py_

```json
{
  "dataset": "PhiUSIIL Phishing URL Dataset (UCI, 2024)",
  "rows_in_file": 235795,
  "unique_sites_used": 219036,
  "train_size": 176594,
  "test_size": 42442,
  "phishing_share": 0.3846,
  "shortcut_rule_accuracy": 0.9896,
  "models": {
    "Random Forest (19 hand-made clues)": {
      "accuracy": 0.8649,
      "precision": 0.9261,
      "recall": 0.6799,
      "f1": 0.7841,
      "roc_auc": 0.885,
      "confusion": {
        "tn": 26294,
        "fp": 831,
        "fn": 4903,
        "tp": 10414
      }
    },
    "Logistic Regression (letter patterns)": {
      "accuracy": 0.8721,
      "precision": 0.8961,
      "recall": 0.7304,
      "f1": 0.8048,
      "roc_auc": 0.9149,
      "confusion": {
        "tn": 25828,
        "fp": 1297,
        "fn": 4130,
        "tp": 11187
      }
    },
    "CyberShield ensemble (average of both)": {
      "accuracy": 0.8801,
      "precision": 0.9471,
      "recall": 0.7073,
      "f1": 0.8098,
      "roc_auc": 0.9158,
      "confusion": {
        "tn": 26520,
        "fp": 605,
        "fn": 4484,
        "tp": 10833
      }
    }
  },
  "feature_importance": [
    {
      "feature": "tld_phish_rate",
      "label": "How often this ending is used for phishing",
      "importance": 0.2971
    },
    {
      "feature": "num_digits",
      "label": "Number of digits",
      "importance": 0.0928
    },
    {
      "feature": "host_length",
      "label": "Length of the website name",
      "importance": 0.0882
    },
    {
      "feature": "digit_ratio",
      "label": "Share of digits",
      "importance": 0.0858
    },
    {
      "feature": "num_subdomains",
      "label": "Number of sub-parts before the real name",
      "importance": 0.0765
    },
    {
      "feature": "num_dots",
      "label": "Number of dots",
      "importance": 0.072
    },
    {
      "feature": "host_entropy",
      "label": "How random the letters look",
      "importance": 0.0637
    },
    {
      "feature": "is_free_hosting",
      "label": "Free website builder",
      "importance": 0.0525
    },
    {
      "feature": "vowel_ratio",
      "label": "Share of vowels",
      "importance": 0.0283
    },
    {
      "feature": "domain_name_length",
      "label": "Length of the owner's name",
      "importance": 0.0271
    },
    {
      "feature": "tld_length",
      "label": "Length of the ending (.com, .xyz...)",
      "importance": 0.0261
    },
    {
      "feature": "digit_letter_mix",
      "label": "Digits mixed into words",
      "importance": 0.0206
    },
    {
      "feature": "longest_label",
      "label": "Longest single part",
      "importance": 0.0204
    },
    {
      "feature": "longest_consonant_run",
      "label": "Longest run of consonants",
      "importance": 0.0195
    },
    {
      "feature": "num_hyphens",
      "label": "Number of hyphens (-)",
      "importance": 0.0185
    },
    {
      "feature": "suspicious_words",
      "label": "Scary words (login, verify...)",
      "importance": 0.0061
    },
    {
      "feature": "brand_in_host_not_owner",
      "label": "Brand name used by someone else",
      "importance": 0.0044
    },
    {
      "feature": "has_punycode",
      "label": "Uses look-alike foreign letters",
      "importance": 0.0002
    },
    {
      "feature": "is_ip",
      "label": "Uses a raw IP address",
      "importance": 0.0
    }
  ],
  "trained_at": "2026-12-06 13:01",
  "training_seconds": 28.9
}
```

## FILE: models/full_link_test.json
_Results saved by full_link_test.py_

```json
{
  "date": "2026-12-11",
  "phishing_source": "OpenPhish community feed (openphish.com/feed.txt)",
  "real_source": "Tranco top sites list (tranco-list.eu), tested as https://<site>/",
  "left_out_because_in_training_data": {
    "phishing": 1,
    "real": 154
  },
  "phishing_tested": 299,
  "phishing_verdicts": {
    "Likely phishing": 290,
    "Looks safe": 7,
    "Suspicious": 2
  },
  "caught_pct": 97.0,
  "warned_pct": 97.7,
  "missed": 7,
  "real_tested": 1000,
  "real_verdicts": {
    "Suspicious": 231,
    "Looks safe": 679,
    "Likely phishing": 90
  },
  "false_alarm_phishing_pct": 9.0,
  "false_alarm_any_warning_pct": 32.1,
  "real_on_official_list": 38,
  "false_alarm_any_warning_pct_not_on_official_list": 33.3,
  "thresholds": {
    "safe_below": 0.35,
    "phishing_from": 0.65
  },
  "seconds": 44.3,
  "examples_missed": [
    {
      "url": "https://www.roblox.com.et/communities/7947109941/Theyknowland25",
      "verdict": "Looks safe",
      "risk": 34,
      "ml": 38,
      "rules": 0,
      "owner": "roblox.com.et",
      "trusted": false,
      "flags": []
    },
    {
      "url": "https://www.yendiband.com/wp-content/languages/gxcvola/cpfwzrt/vtgqred/ki/new.html",
      "verdict": "Looks safe",
      "risk": 19,
      "ml": 22,
      "rules": 0,
      "owner": "yendiband.com",
      "trusted": false,
      "flags": []
    },
    {
      "url": "https://www.roblox.com.pt/users/638006714101/profile",
      "verdict": "Looks safe",
      "risk": 20,
      "ml": 22,
      "rules": 0,
      "owner": "roblox.com.pt",
      "trusted": false,
      "flags": []
    },
    {
      "url": "https://actseraing.be/cz/ipc29ji77znxesfo2hsikps9/",
      "verdict": "Looks safe",
      "risk": 4,
      "ml": 4,
      "rules": 0,
      "owner": "actseraing.be",
      "trusted": false,
      "flags": []
    },
    {
      "url": "https://happiness.com.ar/swiss-pass/",
      "verdict": "Looks safe",
      "risk": 33,
      "ml": 37,
      "rules": 0,
      "owner": "happiness.com.ar",
      "trusted": false,
      "flags": []
    },
    {
      "url": "https://happiness.com.ar/swiss-pass/card.php",
      "verdict": "Looks safe",
      "risk": 33,
      "ml": 37,
      "rules": 0,
      "owner": "happiness.com.ar",
      "trusted": false,
      "flags": []
    },
    {
      "url": "https://www.mchughluxury.com/545445454412.html",
      "verdict": "Looks safe",
      "risk": 20,
      "ml": 22,
      "rules": 0,
      "owner": "mchughluxury.com",
      "trusted": false,
      "flags": []
    }
  ],
  "examples_false_alarm": [
    {
      "url": "https://fbcdn.net/",
      "verdict": "Likely phishing",
      "risk": 66,
      "ml": 73,
      "rules": 0,
      "owner": "fbcdn.net",
      "trusted": false,
      "flags": []
    },
    {
      "url": "https://googleapis.com/",
      "verdict": "Likely phishing",
      "risk": 85,
      "ml": 84,
      "rules": 40,
      "owner": "googleapis.com",
      "trusted": false,
      "flags": [
        "Mentions 'google' but is not google's official site"
      ]
    },
    {
      "url": "https://hicloudcam.com/",
      "verdict": "Likely phishing",
      "risk": 84,
      "ml": 81,
      "rules": 40,
      "owner": "hicloudcam.com",
      "trusted": false,
      "flags": [
        "Mentions 'icloud' but is not icloud's official site"
      ]
    },
    {
      "url": "https://mail.ru/",
      "verdict": "Likely phishing",
      "risk": 69,
      "ml": 77,
      "rules": 0,
      "owner": "mail.ru",
      "trusted": false,
      "flags": []
    },
    {
      "url": "https://googlevideo.com/",
      "verdict": "Likely phishing",
      "risk": 79,
      "ml": 73,
      "rules": 40,
      "owner": "googlevideo.com",
      "trusted": false,
      "flags": [
        "Mentions 'google' but is not google's official site"
      ]
    },
    {
      "url": "https://cloud.microsoft/",
      "verdict": "Likely phishing",
      "risk": 84,
      "ml": 78,
      "rules": 45,
      "owner": "cloud.microsoft",
      "trusted": false,
      "flags": [
        "Imitates icloud.com"
      ]
    },
    {
      "url": "https://apple-dns.net/",
      "verdict": "Likely phishing",
      "risk": 88,
      "ml": 89,
      "rules": 40,
      "owner": "apple-dns.net",
      "trusted": false,
      "flags": [
        "Mentions 'apple' but is not apple's official site"
      ]
    },
    {
      "url": "https://googleusercontent.com/",
      "verdict": "Likely phishing",
      "risk": 85,
      "ml": 84,
      "rules": 40,
      "owner": "googleusercontent.com",
      "trusted": false,
      "flags": [
        "Mentions 'google' but is not google's official site"
      ]
    },
    {
      "url": "https://googlesyndication.com/",
      "verdict": "Likely phishing",
      "risk": 75,
      "ml": 64,
      "rules": 40,
      "owner": "googlesyndication.com",
      "trusted": false,
      "flags": [
        "Mentions 'google' but is not google's official site"
      ]
    },
    {
      "url": "https://googledomains.com/",
      "verdict": "Likely phishing",
      "risk": 82,
      "ml": 77,
      "rules": 40,
      "owner": "googledomains.com",
      "trusted": false,
      "flags": [
        "Mentions 'google' but is not google's official site"
      ]
    },
    {
      "url": "https://windowsupdate.com/",
      "verdict": "Likely phishing",
      "risk": 70,
      "ml": 75,
      "rules": 8,
      "owner": "windowsupdate.com",
      "trusted": false,
      "flags": [
        "Pressure words: update"
      ]
    },
    {
      "url": "https://amazonvideo.com/",
      "verdict": "Likely phishing",
      "risk": 73,
      "ml": 62,
      "rules": 40,
      "owner": "amazonvideo.com",
      "trusted": false,
      "flags": [
        "Mentions 'amazon' but is not amazon's official site"
      ]
    },
    {
      "url": "https://cdninstagram.com/",
      "verdict": "Likely phishing",
      "risk": 78,
      "ml": 70,
      "rules": 40,
      "owner": "cdninstagram.com",
      "trusted": false,
      "flags": [
        "Mentions 'instagram' but is not instagram's official site"
      ]
    },
    {
      "url": "https://workers.dev/",
      "verdict": "Likely phishing",
      "risk": 81,
      "ml": 81,
      "rules": 28,
      "owner": "workers.dev",
      "trusted": false,
      "flags": [
        "Ending '.dev' is popular with scammers",
        "Built on a free website service"
      ]
    },
    {
      "url": "https://2mdn.net/",
      "verdict": "Likely phishing",
      "risk": 66,
      "ml": 73,
      "rules": 0,
      "owner": "2mdn.net",
      "trusted": false,
      "flags": []
    }
  ]
}
```

## FILE: tests/test_cybershield.py
_36 automatic checks that the app works_

```python
r"""
Automatic tests. Run:  .venv\Scripts\python.exe -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from detector import analyze, edit_distance  # noqa: E402
from url_tools import registered_domain, split_url  # noqa: E402

REAL = [
    "https://www.google.com/search?q=python",
    "https://accounts.google.com/signin",
    "https://github.com/pallets/flask",
    "https://www.onlinesbi.sbi/",
    "https://en.wikipedia.org/wiki/Phishing",
    "https://www.amazon.in/gp/cart",
    "https://www.irctc.co.in/nget/train-search",
    "https://stackoverflow.com/questions/1",
    "https://www.vtu.ac.in/",
    "https://www.bbc.co.uk/news",
    "https://docs.python.org/3/",
    "https://sbi.bank.in/",
]

FAKE = [
    "http://paypa1.com/login",
    "http://sbi-kyc-update.xyz/verify",
    "https://www.google.com@evil-site.ru/login",
    "http://192.168.10.5/hdfc/login.php",
    "https://secure-login.paypal.com.account-verify.top/webscr",
    "http://amaz0n-offers.in/claim-gift",
    "https://hdfc-netbanking-alert.web.app/",
    "http://irctc-refund.online/form",
    "https://xn--pple-43d.com/",
    "http://www.free-recharge-jio.tk/",
    "https://download-sbi-yono.com/app/SBI_YONO.apk",
    "https://www.facebok.com/",
    "https://instagram-verify-badge.com/login",
]


class TestUrlParts(unittest.TestCase):
    def test_registered_domain(self):
        self.assertEqual(registered_domain("www.sbi.co.in"), "sbi.co.in")
        self.assertEqual(registered_domain("login.paypal.com.secure-check.xyz"), "secure-check.xyz")
        self.assertEqual(registered_domain("fake-bank.web.app"), "fake-bank.web.app")
        self.assertEqual(registered_domain("sbi.bank.in"), "sbi.bank.in")

    def test_at_sign_trick(self):
        p = split_url("https://www.google.com@evil.ru/x")
        self.assertEqual(p["registered_domain"], "evil.ru")
        self.assertTrue(p["userinfo"])

    def test_no_scheme(self):
        self.assertEqual(split_url("paypal.com/login")["registered_domain"], "paypal.com")

    def test_edit_distance(self):
        self.assertEqual(edit_distance("facebok", "facebook"), 1)
        self.assertEqual(edit_distance("google", "google"), 0)


class TestDetector(unittest.TestCase):
    def test_real_sites_are_safe(self):
        for url in REAL:
            with self.subTest(url=url):
                self.assertEqual(analyze(url)["verdict"], "Looks safe")

    def test_fake_sites_are_caught(self):
        for url in FAKE:
            with self.subTest(url=url):
                self.assertEqual(analyze(url)["verdict"], "Likely phishing")

    def test_short_link_is_suspicious(self):
        self.assertEqual(analyze("https://bit.ly/3xYz12")["verdict"], "Suspicious")

    def test_redirect_on_trusted_site_is_suspicious(self):
        self.assertEqual(analyze("https://www.google.com/url?q=http://evil.xyz")["verdict"], "Suspicious")

    def test_bad_input(self):
        for bad in ["", "   ", "not a url", "x" * 3000, "http://[abc", "t[):~0N%/ $g", "\x00"]:
            with self.subTest(bad=bad[:20]):
                self.assertFalse(analyze(bad)["ok"])

    def test_reasons_given(self):
        r = analyze("http://paypa1.com/login")
        self.assertTrue(any("paypal.com" in f["title"] for f in r["flags"]))


class TestWebApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import database
        database.DB_PATH = Path(__file__).parent / "test.db"
        from app import app
        database.init_db()
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        import database
        database.DB_PATH.unlink(missing_ok=True)

    def test_pages_load(self):
        for page in ["/", "/learn", "/quiz", "/dashboard", "/how", "/ask"]:
            with self.subTest(page=page):
                self.assertEqual(self.client.get(page).status_code, 200)

    def test_check_form(self):
        res = self.client.post("/check", data={"url": "http://paypa1.com/login"})
        self.assertIn(b"Likely phishing", res.data)

    def test_bulk(self):
        res = self.client.post("/bulk", data={"urls": "https://github.com\nhttp://paypa1.com\nnot a url"})
        self.assertIn(b"Checked 3 links", res.data)

    def test_api(self):
        res = self.client.post("/api/check", json={"url": "https://www.onlinesbi.sbi/"})
        self.assertEqual(res.get_json()["verdict"], "Looks safe")
        self.assertEqual(self.client.post("/api/check", json={}).status_code, 400)

    def test_quiz_scoring(self):
        from quiz_data import QUESTIONS
        answers = {f"q{i}": str(q["answer"]) for i, q in enumerate(QUESTIONS)}
        res = self.client.post("/quiz", data={**answers, "name": "Tester"})
        self.assertIn(f"{len(QUESTIONS)} / {len(QUESTIONS)}".encode(), res.data)

    def test_html_is_escaped(self):
        res = self.client.post("/check", data={"url": "http://x.com/<script>alert(1)</script>"})
        self.assertNotIn(b"<script>alert(1)</script>", res.data)

    def test_ask_page(self):
        res = self.client.post("/ask", data={"q": "which algorithm did you use"})
        self.assertIn(b"Random Forest", res.data)
        res = self.client.post("/ask", data={"q": "<script>alert(1)</script>"})
        self.assertNotIn(b"<script>alert(1)</script>", res.data)

    def test_ask_api(self):
        r = self.client.post("/api/ask", json={"q": "why is accuracy only 88"}).get_json()
        self.assertTrue(r["found"])
        self.assertEqual(r["id"], "shortcut")
        self.assertEqual(self.client.post("/api/ask", json={}).status_code, 400)


class TestSecurity(unittest.TestCase):
    """The website must not crash on odd input and must refuse tricks from other websites."""

    @classmethod
    def setUpClass(cls):
        import database
        database.DB_PATH = Path(__file__).parent / "test_sec.db"
        from app import app
        database.init_db()
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        import database
        database.DB_PATH.unlink(missing_ok=True)

    def test_odd_input_never_crashes(self):
        for u in ["http://[abc", "http://a.com:99999/", "javascript:alert(1)", "http://\u202egoogle.com", "%00"]:
            with self.subTest(u=u):
                self.assertLess(self.client.post("/check", data={"url": u}).status_code, 500)
                self.assertLess(self.client.post("/api/check", json={"url": u}).status_code, 500)
        self.assertEqual(self.client.post("/bulk", data={"urls": "http://[abc\ngithub.com"}).status_code, 200)

    def test_api_rejects_non_object_json(self):
        for body in ([1, 2], "text", 5, True, None):
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/api/check", json=body).status_code, 400)
                self.assertEqual(self.client.post("/api/ask", json=body).status_code, 400)

    def test_forms_from_other_websites_are_blocked(self):
        res = self.client.post("/history/clear", headers={"Origin": "https://evil.example"})
        self.assertEqual(res.status_code, 403)
        res = self.client.post("/history/clear", headers={"Origin": "null"})
        self.assertEqual(res.status_code, 403)
        res = self.client.post("/history/clear", headers={"Origin": "http://localhost"})
        self.assertEqual(res.status_code, 302)

    def test_wrong_host_is_refused(self):
        self.assertEqual(self.client.get("/", headers={"Host": "evil.example"}).status_code, 400)

    def test_security_headers(self):
        h = self.client.get("/").headers
        self.assertIn("script-src 'self'", h["Content-Security-Policy"])
        self.assertIn("frame-ancestors 'none'", h["Content-Security-Policy"])
        self.assertEqual(h["X-Frame-Options"], "DENY")
        self.assertEqual(h["X-Content-Type-Options"], "nosniff")

    def test_no_inline_scripts(self):
        # The strict policy blocks inline JavaScript, so none of our pages may use it.
        for page in ["/", "/learn", "/quiz", "/dashboard", "/how", "/ask"]:
            with self.subTest(page=page):
                html = self.client.get(page).get_data(as_text=True)
                self.assertNotRegex(html, r"<script>|<script [^>]*>[^<]|\son[a-z]+=")

    def test_errors_are_friendly(self):
        self.assertIn(b"Use the form", self.client.get("/check").data)


class TestVisitorMode(unittest.TestCase):
    """share.ps1 gives a public link. Visitors may use the site but never see, change or fill the history."""
    VISITOR = {"Cf-Connecting-IP": "203.0.113.7"}
    PUBLIC_URL = "https://demo-link.trycloudflare.com"

    @classmethod
    def setUpClass(cls):
        import database
        database.DB_PATH = Path(__file__).parent / "test_vis.db"
        import app as app_module
        database.init_db()
        cls.db, cls.app_module = database, app_module
        cls.client = app_module.app.test_client()

    @classmethod
    def tearDownClass(cls):
        cls.app_module.app.config["PUBLIC"] = False
        cls.db.DB_PATH.unlink(missing_ok=True)

    def setUp(self):
        self.app_module.app.config["PUBLIC"] = True
        self.app_module._hits.clear()

    def visit(self, method, path, ip="203.0.113.7", **kw):
        return self.client.open(path, method=method, base_url=self.PUBLIC_URL,
                                headers={"Cf-Connecting-IP": ip}, **kw)

    def test_normal_mode_refuses_tunnels(self):
        self.app_module.app.config["PUBLIC"] = False
        self.assertEqual(self.visit("GET", "/").status_code, 400)
        self.assertEqual(self.client.get("/", headers={"X-Forwarded-For": "203.0.113.7"}).status_code, 400)
        self.assertEqual(self.client.get("/", base_url=self.PUBLIC_URL).status_code, 400)
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_other_addresses_refused_while_sharing(self):
        self.assertEqual(self.client.get("/", base_url="http://evil.example", headers=self.VISITOR).status_code, 400)

    def test_visitor_can_use_site_but_nothing_is_saved(self):
        before = self.db.stats()
        home = self.visit("GET", "/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Live demo", home.data)
        res = self.visit("POST", "/check", data={"url": "http://paypa1.com/login"})
        self.assertIn(b"Likely phishing", res.data)
        self.assertEqual(self.visit("POST", "/bulk", data={"urls": "github.com\npaypa1.com"}).status_code, 200)
        self.assertEqual(self.visit("POST", "/quiz", data={"name": "Visitor", "q0": "1"}).status_code, 200)
        self.assertEqual(self.visit("POST", "/api/ask", json={"q": "which algorithm"}).status_code, 200)
        after = self.db.stats()
        self.assertEqual((after["total"], after["quiz_count"]), (before["total"], before["quiz_count"]))

    def test_visitor_cannot_see_or_clear_history(self):
        self.client.post("/check", data={"url": "http://secret-owner-link.example/reset"})   # the owner, at the laptop
        res = self.visit("GET", "/dashboard")
        self.assertEqual(res.status_code, 403)
        self.assertNotIn(b"secret-owner-link", res.data)
        self.assertEqual(self.visit("POST", "/history/clear").status_code, 403)
        self.assertGreaterEqual(self.db.stats()["total"], 1)
        self.assertIn(b"secret-owner-link", self.client.get("/dashboard").data)   # the owner still sees it

    def test_visitor_rate_limit(self):
        for _ in range(self.app_module.VISITOR_POST_LIMIT):
            self.assertEqual(self.visit("POST", "/api/check", json={"url": "github.com"}).status_code, 200)
        self.assertEqual(self.visit("POST", "/api/check", json={"url": "github.com"}).status_code, 429)
        self.assertEqual(self.visit("POST", "/api/check", ip="198.51.100.9", json={"url": "github.com"}).status_code, 200)
        for _ in range(self.app_module.VISITOR_POST_LIMIT + 5):   # the owner is never limited
            self.assertEqual(self.client.post("/api/check", json={"url": "github.com"}).status_code, 200)


class TestAskBot(unittest.TestCase):
    """The answer bot must pick the right checked answer, and say "I don't know" to off-topic questions."""

    def test_questions_match(self):
        from assistant import ask
        cases = {
            "wt algo u used": "algorithm", "which ML model is used": "algorithm",
            "explain random forest simply": "random_forest", "what is tf idf": "tfidf",
            "why two algorithms": "ensemble", "what are the features": "features",
            "what are the 18 rules": "rules", "how do you calculate the risk": "score",
            "how did u pick 35 and 65": "thresholds", "what is the real owner of a link": "owner",
            "what dataset": "dataset", "why is accuracy low compared to papers": "shortcut",
            "accuracy of the model": "results", "difference between precision and recall": "metrics_meaning",
            "live test results": "live_test", "why false positives": "false_alarms",
            "is my data sent anywhere": "privacy", "is https enough": "https",
            "how is it different from virustotal": "unique", "limitations of your project": "limits",
            "future work": "future", "what database u used": "database", "who is your guide": "team",
        }
        for q, want in cases.items():
            with self.subTest(q=q):
                r = ask(q)
                self.assertTrue(r["found"])
                self.assertEqual(r["id"], want)

    def test_off_topic_is_refused(self):
        from assistant import ask
        for q in ["what is the capital of france", "who won the ipl", "how to cook biryani", "tell me a joke"]:
            with self.subTest(q=q):
                self.assertFalse(ask(q)["found"])
        self.assertFalse(ask("")["ok"])

    def test_code_samples_are_real(self):
        from assistant import KB, code_snippet
        for e in KB:
            for file, name, start, n in e.get("code", []):
                with self.subTest(id=e["id"], file=file, name=name):
                    self.assertIsNotNone(code_snippet(file, name, start, n))

    def test_pages_exist(self):
        from app import app
        from assistant import KB
        endpoints = set(app.view_functions)
        for e in KB:
            if e.get("page"):
                self.assertIn(e["page"], endpoints)

    def test_numbers_match_metrics(self):
        import json
        from assistant import KB
        m = json.loads((Path(__file__).resolve().parent.parent / "models" / "metrics.json").read_text())
        ens = m["models"]["CyberShield ensemble (average of both)"]
        text = next(e["answer"] for e in KB if e["id"] == "results")
        for key in ("accuracy", "precision", "recall"):
            self.assertIn(f"{ens[key] * 100:.1f}%", text)
        self.assertIn(f"{m['test_size']:,}", text)

    def test_answer_html_is_escaped(self):
        from assistant import to_html
        self.assertNotIn("<script>", str(to_html("**hi** <script>x</script>")))


if __name__ == "__main__":
    unittest.main()
```

## FILE: requirements.txt
_Python libraries used_

```text
flask==3.1.3
scikit-learn==1.9.1
pandas==3.1.2
joblib==1.6.0
numpy==2.5.5
```

## FILE: run.ps1
_One-click start script (laptop only)_

```powershell
# run.ps1 - start CyberShield.  Use:  powershell -ExecutionPolicy Bypass -File .\run.ps1
Set-Location -Path $PSScriptRoot
Write-Host "Folder: $(Get-Location)"

$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "Setting up the Python environment (first time only)..."
    py -m venv .venv
    & $py -m pip install --disable-pip-version-check -r requirements.txt
}

if (-not (Test-Path "models\cybershield_model.joblib")) {
    Write-Host "Training the model (first time only, about 30 seconds)..."
    & $py train.py
}

Write-Host ""
Write-Host "CyberShield is running at  http://127.0.0.1:5000"
Write-Host "Press Ctrl+C in this window to stop it."
Start-Process "http://127.0.0.1:5000"
& $py app.py
```

## FILE: share.ps1
_Shares the site with a public link through a Cloudflare tunnel, in visitor mode_

```powershell
# share.ps1 - share CyberShield with a public https link, for as long as this window stays open.
#   Use:  powershell -ExecutionPolicy Bypass -File .\share.ps1
#
# How it works: CyberShield starts in "visitor mode" on 127.0.0.1:5055 (still only reachable from this
# laptop), and Cloudflare's free tunnel (tools\cloudflared.exe) gives it a random public link.
# Visitors: their links are checked but never saved, they can't see or clear the dashboard,
# and each visitor is rate-limited. Press Ctrl+C or close this window to stop sharing.
Set-Location -Path $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$cf = Join-Path $PSScriptRoot "tools\cloudflared.exe"
$port = 5055

if (-not (Test-Path $py)) { Write-Host "Run run.ps1 once first (it sets up Python)."; exit 1 }
if (-not (Test-Path $cf)) {
    Write-Host "tools\cloudflared.exe is missing. Download cloudflared-windows-amd64.exe from"
    Write-Host "https://github.com/cloudflare/cloudflared/releases and save it as tools\cloudflared.exe"
    exit 1
}
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "Port $port is busy. Is share.ps1 already running in another window?"; exit 1
}

$logs = Join-Path $env:TEMP "cybershield-share"
New-Item -ItemType Directory -Force $logs | Out-Null
Get-ChildItem $logs -File | Remove-Item -ErrorAction SilentlyContinue

# Children share this window, so Ctrl+C or closing the window stops them too.
$env:CYBERSHIELD_PUBLIC = "1"
$env:CYBERSHIELD_PORT = "$port"
$app = Start-Process -FilePath $py -ArgumentList "app.py" -NoNewWindow -PassThru `
    -RedirectStandardOutput "$logs\app-out.log" -RedirectStandardError "$logs\app.log"
$tun = Start-Process -FilePath $cf -ArgumentList "tunnel", "--no-autoupdate", "--url", "http://127.0.0.1:$port" `
    -NoNewWindow -PassThru -RedirectStandardOutput "$logs\tunnel-out.log" -RedirectStandardError "$logs\tunnel.log"

try {
    Write-Host "Starting CyberShield and the Cloudflare tunnel..."
    $url = $null
    for ($i = 0; $i -lt 60 -and -not $url; $i++) {
        Start-Sleep -Seconds 1
        if ($app.HasExited -or $tun.HasExited) { break }
        $m = Select-String -Path "$logs\tunnel.log" -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' -ErrorAction SilentlyContinue |
            Select-Object -First 1
        if ($m) { $url = $m.Matches[0].Value }
    }
    if (-not $url) {
        Write-Host "Could not get a public link. Check your internet, then try again."
        Write-Host "Details: $logs\tunnel.log and $logs\app.log"
        exit 1
    }
    Set-Clipboard -Value $url
    Write-Host ""
    Write-Host "  CyberShield is shared at:  $url" -ForegroundColor Green
    Write-Host "  (copied - paste it in WhatsApp. It may take up to a minute to start working.)"
    Write-Host ""
    Write-Host "  Anyone with this link can use CyberShield while this window is open."
    Write-Host "  Their links are not saved and they cannot see your dashboard."
    Write-Host "  You can still use it here at http://127.0.0.1:$port"
    Write-Host ""
    Write-Host "  Press Ctrl+C (or close this window) to stop sharing."
    while (-not $app.HasExited -and -not $tun.HasExited) { Start-Sleep -Seconds 1 }
    if ($app.HasExited) { Write-Host "CyberShield stopped. Details: $logs\app.log" }
    if ($tun.HasExited) { Write-Host "The tunnel stopped. Details: $logs\tunnel.log" }
}
finally {
    # /T also stops the real Python that the venv's python.exe starts inside it.
    foreach ($p in @($tun, $app)) { if ($p -and -not $p.HasExited) { taskkill /T /F /PID $p.Id 2>&1 | Out-Null } }
    Write-Host "Sharing stopped. The public link no longer works."
}
```

## FILE: static/app.js
_Small browser-side script_

```javascript
// CyberShield - small helpers. No tracking, no external scripts.
document.addEventListener("DOMContentLoaded", () => {
  // Tabs on the home page: "One link" / "Many links"
  document.querySelectorAll("[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-tab]").forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll("[data-panel]").forEach((p) => {
        p.hidden = p.dataset.panel !== btn.dataset.tab;
      });
    });
  });

  // Forms that ask "are you sure?" first (no inline JavaScript, so the strict security policy can block injected scripts)
  document.querySelectorAll("form[data-confirm]").forEach((f) => {
    f.addEventListener("submit", (e) => { if (!confirm(f.dataset.confirm)) e.preventDefault(); });
  });

  // Example chips fill the input box
  document.querySelectorAll("[data-example]").forEach((chip) => {
    chip.addEventListener("click", () => {
      const input = document.getElementById("url");
      if (input) { input.value = chip.dataset.example; input.focus(); }
    });
  });

  // Animate the risk gauge
  document.querySelectorAll(".gauge .bar").forEach((bar) => {
    const risk = Number(bar.dataset.risk || 0);
    const len = 2 * Math.PI * 52;
    bar.style.strokeDasharray = len;
    bar.style.strokeDashoffset = len;
    // setTimeout (not requestAnimationFrame) so the arc is drawn even if the tab opens in the background
    setTimeout(() => { bar.style.strokeDashoffset = len * (1 - risk / 100); }, 80);
  });

  // Quiz progress bar
  const quiz = document.getElementById("quiz");
  if (quiz) {
    const total = Number(quiz.dataset.total);
    const fill = document.querySelector(".progress .fill");
    const label = document.getElementById("answered");
    const update = () => {
      const done = new Set([...quiz.querySelectorAll("input[type=radio]:checked")].map((i) => i.name)).size;
      fill.style.width = (100 * done / total) + "%";
      label.textContent = done;
    };
    quiz.addEventListener("change", update);
    quiz.addEventListener("submit", (e) => {
      const done = new Set([...quiz.querySelectorAll("input[type=radio]:checked")].map((i) => i.name)).size;
      if (done < total && !confirm(`You answered ${done} of ${total}. Submit anyway?`)) e.preventDefault();
    });
  }

  // Ask CyberShield: send the question, show the checked answer as chat bubbles.
  const askForm = document.getElementById("ask-form");
  const log = document.getElementById("chat-log");
  if (askForm && log) {
    const input = document.getElementById("q");
    const shield = log.querySelector(".msg-av").outerHTML;
    const el = (tag, cls, text) => {
      const e = document.createElement(tag);
      if (cls) e.className = cls;
      if (text !== undefined) e.textContent = text;
      return e;
    };
    const chips = (list) => {
      const box = el("div", "examples related");
      list.forEach((q) => { const c = el("button", "chip", q); c.type = "button"; c.dataset.ask = q; box.append(c); });
      return box;
    };
    const botMsg = () => {
      const m = el("div", "msg bot");
      m.insertAdjacentHTML("afterbegin", shield);
      const body = el("div", "msg-body");
      m.append(body);
      log.append(m);
      return body;
    };
    const send = async (q) => {
      q = q.trim();
      if (!q) return;
      const u = el("div", "msg user");
      u.append(el("div", "msg-body", q));
      log.append(u);
      const body = botMsg();
      body.append(el("p", "typing", "Looking for a checked answer..."));
      if (window.shieldy) window.shieldy.react("think", "Hmm, let me look that up...");
      log.scrollTop = log.scrollHeight;
      let r;
      try {
        const res = await fetch("/api/ask", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ q }) });
        r = await res.json();
      } catch (e) {
        r = { ok: false, error: "Something went wrong. Is the CyberShield app still running?" };
      }
      body.textContent = "";
      if (!r.ok) {
        body.append(el("p", "", r.error));
      } else if (r.found) {
        body.append(el("p", "msg-title", r.title));
        const say = el("div", "say");
        say.append(el("span", "say-lbl", "Say it like this"), document.createTextNode(r.say));
        body.append(say);
        const ans = el("div", "answer");
        ans.innerHTML = r.answer_html; // already escaped by the server (assistant.to_html)
        body.append(ans);
        r.code.forEach((c) => {
          const blk = el("div", "code-blk");
          blk.append(el("div", "code-file", `${c.file} · line ${c.line}`), el("pre", "", c.text));
          body.append(blk);
        });
        if (r.page_url) {
          const p = el("p", "small");
          const a = el("a", "", `See it on the ${r.page.charAt(0).toUpperCase() + r.page.slice(1)} page →`);
          a.href = r.page_url;
          p.append(a);
          body.append(p);
        }
      } else {
        const p = el("p");
        p.append("I don't have a checked answer for that yet. I only answer questions about ", el("b", "", "CyberShield"), ", so I won't guess.");
        body.append(p, el("p", "small muted", "Maybe you meant one of these:"));
      }
      if (r.ok && r.related && r.related.length) body.append(chips(r.related));
      log.scrollTop = log.scrollHeight;
      if (window.shieldy) {
        if (r.ok && r.found) window.shieldy.react("happy", "Found it! That answer is checked against our files.");
        else window.shieldy.react("unsure", "I don't know that one, so I won't guess. Try another question!");
      }
    };
    askForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const q = input.value;
      input.value = "";
      send(q);
      input.focus();
    });
    log.addEventListener("click", (e) => {
      const chip = e.target.closest("[data-ask]");
      if (chip) send(chip.dataset.ask);
    });
  }

  // Shieldy the mascot: each click does a random trick and says a safety tip
  const buddy = document.querySelector(".mascot-wrap");
  if (buddy) {
    const bubble = buddy.querySelector(".bubble");
    const tricks = ["do-jump", "do-spin", "do-wave", "do-dance", "do-scan"];
    const tips = [
      "Banks never ask for your OTP. Not by call, SMS or email!",
      "Read the name right before the first single '/'. That's the real owner.",
      "A padlock means encrypted, not genuine. Scam sites have them too.",
      "You never need your UPI PIN to RECEIVE money.",
      "Only install apps from Play Store. Never .apk files from links!",
      "'Account blocked! Act now!' Hurry is a scammer's favourite trick.",
      "Lost money to fraud? Call 1930 or visit cybercrime.gov.in at once.",
      "Turn on two-factor login for email, Instagram and banking.",
      "Paste any link in the box and I'll check it for you!",
    ];
    let lastTrick = "", lastTip = -1, timer = 0, trickTimer = 0;
    const heartSvg = '<svg viewBox="0 0 7 6" shape-rendering="crispEdges" fill="#FF6B8B">' +
      '<rect x="1" y="0" width="2" height="1"/><rect x="4" y="0" width="2" height="1"/><rect x="0" y="1" width="7" height="2"/>' +
      '<rect x="1" y="3" width="5" height="1"/><rect x="2" y="4" width="3" height="1"/><rect x="3" y="5" width="1" height="1"/></svg>';

    const hearts = (n) => {
      for (let i = 0; i < n; i++) {
        const h = document.createElement("span");
        h.className = "s-heart";
        h.innerHTML = heartSvg;
        h.style.setProperty("--dx", `${(i - (n - 1) / 2) * 18}px`);
        h.style.animationDelay = `${i * 120}ms`;
        buddy.appendChild(h);
        setTimeout(() => h.remove(), 1500 + i * 120);
      }
    };

    buddy.addEventListener("click", () => {
      let trick;
      do { trick = tricks[Math.floor(Math.random() * tricks.length)]; } while (trick === lastTrick);
      let tip;
      do { tip = Math.floor(Math.random() * tips.length); } while (tip === lastTip);
      lastTrick = trick; lastTip = tip;

      buddy.classList.remove(...tricks, "do-wiggle", "happy", "talk");
      void buddy.offsetWidth;                       // restart the animation if clicked again quickly
      buddy.classList.add(trick, "happy", "talk");
      bubble.textContent = tips[tip];
      hearts(trick === "do-dance" || trick === "do-jump" ? 3 : 1);

      clearTimeout(trickTimer); clearTimeout(timer);
      trickTimer = setTimeout(() => buddy.classList.remove(trick, "happy"), 1000);
      timer = setTimeout(() => buddy.classList.remove("talk"), 4000);
      lastClick = Date.now();
    });

    // Other parts of the page (the Ask chat) can make Shieldy react
    window.shieldy = {
      react(kind, text) {
        buddy.classList.remove(...tricks, "do-wiggle", "happy", "thinking", "mood-warn");
        void buddy.offsetWidth;
        bubble.textContent = text;
        buddy.classList.add("talk");
        clearTimeout(trickTimer); clearTimeout(timer);
        lastClick = Date.now();
        if (kind === "think") { buddy.classList.add("thinking"); return; }
        if (kind === "happy") { buddy.classList.add("happy", "do-jump"); hearts(1); }
        if (kind === "unsure") buddy.classList.add("mood-warn", "do-wiggle");
        trickTimer = setTimeout(() => buddy.classList.remove("do-jump", "do-wiggle", "happy", "mood-warn"), 2200);
        timer = setTimeout(() => buddy.classList.remove("talk"), 4000);
      },
    };

    // On the result page Shieldy says what it thinks of the link straight away
    if (buddy.dataset.say) {
      buddy.classList.add("talk");
      timer = setTimeout(() => buddy.classList.remove("talk"), 5000);
    }

    // Now and then Shieldy does a small trick by itself, so it feels alive
    let lastClick = 0;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const idle = () => {
      const busy = buddy.matches(":hover") || buddy.className.includes("do-") || Date.now() - lastClick < 6000;
      if (!calm && !document.hidden && !busy) {
        const t = ["do-wave", "do-wiggle", "do-scan"][Math.floor(Math.random() * 3)];
        buddy.classList.add(t);
        setTimeout(() => buddy.classList.remove(t), 1000);
      }
      setTimeout(idle, 9000 + Math.random() * 7000);
    };
    setTimeout(idle, 5000);
  }
});
```

## FILE: templates/_shieldy.html
_Web page template_

```html
{# Shieldy the pixel mascot. Used on the home page, the result page and in the footer. #}
<svg class="mascot" viewBox="0 0 20 16" shape-rendering="crispEdges" aria-hidden="true"><g class="s-ant"><rect x="9" y="0" width="2" height="1" fill="#1B2160"/><rect x="8" y="1" width="1" height="2" fill="#1B2160"/><rect x="11" y="1" width="1" height="2" fill="#1B2160"/><rect x="9" y="3" width="2" height="1" fill="#1B2160"/><rect class="s-ball" x="9" y="1" width="2" height="2" fill="#FF8A5B"/><rect x="9" y="1" width="1" height="1" fill="#FFFFFF"/></g><g class="s-body"><rect x="5" y="4" width="10" height="1" fill="#1B2160"/><rect x="3" y="5" width="2" height="1" fill="#1B2160"/><rect x="5" y="5" width="3" height="1" fill="#909CFF"/><rect x="8" y="5" width="7" height="1" fill="#5B6CF5"/><rect x="15" y="5" width="2" height="1" fill="#1B2160"/><rect x="2" y="6" width="1" height="1" fill="#1B2160"/><rect x="3" y="6" width="2" height="1" fill="#909CFF"/><rect x="5" y="6" width="12" height="1" fill="#5B6CF5"/><rect x="17" y="6" width="1" height="1" fill="#1B2160"/><rect x="1" y="7" width="1" height="1" fill="#1B2160"/><rect x="2" y="7" width="1" height="1" fill="#909CFF"/><rect x="3" y="7" width="15" height="1" fill="#5B6CF5"/><rect x="18" y="7" width="1" height="1" fill="#1B2160"/><rect x="1" y="8" width="1" height="1" fill="#1B2160"/><rect x="2" y="8" width="16" height="1" fill="#5B6CF5"/><rect x="18" y="8" width="1" height="1" fill="#1B2160"/><rect x="1" y="9" width="1" height="1" fill="#1B2160"/><rect x="2" y="9" width="16" height="1" fill="#5B6CF5"/><rect x="18" y="9" width="1" height="1" fill="#1B2160"/><rect x="1" y="10" width="1" height="1" fill="#1B2160"/><rect x="2" y="10" width="16" height="1" fill="#5B6CF5"/><rect x="18" y="10" width="1" height="1" fill="#1B2160"/><rect x="1" y="11" width="1" height="1" fill="#1B2160"/><rect x="2" y="11" width="2" height="1" fill="#5B6CF5"/><rect x="4" y="11" width="2" height="1" fill="#FF9DB4"/><rect x="6" y="11" width="2" height="1" fill="#5B6CF5"/><rect x="8" y="11" width="1" height="1" fill="#141833"/><rect x="9" y="11" width="2" height="1" fill="#5B6CF5"/><rect x="11" y="11" width="1" height="1" fill="#141833"/><rect x="12" y="11" width="2" height="1" fill="#5B6CF5"/><rect x="14" y="11" width="2" height="1" fill="#FF9DB4"/><rect x="16" y="11" width="2" height="1" fill="#5B6CF5"/><rect x="18" y="11" width="1" height="1" fill="#1B2160"/><rect x="2" y="12" width="1" height="1" fill="#1B2160"/><rect x="3" y="12" width="6" height="1" fill="#5B6CF5"/><rect x="9" y="12" width="2" height="1" fill="#141833"/><rect x="11" y="12" width="6" height="1" fill="#5B6CF5"/><rect x="17" y="12" width="1" height="1" fill="#1B2160"/><rect x="3" y="13" width="2" height="1" fill="#1B2160"/><rect x="5" y="13" width="10" height="1" fill="#4352DB"/><rect x="15" y="13" width="2" height="1" fill="#1B2160"/><rect x="4" y="14" width="1" height="1" fill="#1B2160"/><rect x="5" y="14" width="2" height="1" fill="#4352DB"/><rect x="7" y="14" width="6" height="1" fill="#1B2160"/><rect x="13" y="14" width="2" height="1" fill="#4352DB"/><rect x="15" y="14" width="1" height="1" fill="#1B2160"/><rect x="5" y="15" width="2" height="1" fill="#1B2160"/><rect x="13" y="15" width="2" height="1" fill="#1B2160"/></g><g class="s-arm-l"><rect x="0" y="9" width="1" height="1" fill="#1B2160"/><rect x="1" y="9" width="1" height="1" fill="#5B6CF5"/><rect x="1" y="8" width="1" height="1" fill="#1B2160"/><rect x="1" y="10" width="1" height="1" fill="#1B2160"/></g><g class="s-arm-r"><rect x="19" y="9" width="1" height="1" fill="#1B2160"/><rect x="18" y="9" width="1" height="1" fill="#5B6CF5"/><rect x="18" y="8" width="1" height="1" fill="#1B2160"/><rect x="18" y="10" width="1" height="1" fill="#1B2160"/></g><g class="s-eyes"><rect x="6" y="8" width="1" height="1" fill="#FFFFFF"/><rect x="7" y="8" width="1" height="1" fill="#141833"/><rect x="12" y="8" width="1" height="1" fill="#FFFFFF"/><rect x="13" y="8" width="1" height="1" fill="#141833"/><rect x="6" y="9" width="2" height="1" fill="#141833"/><rect x="12" y="9" width="2" height="1" fill="#141833"/><rect x="6" y="10" width="2" height="1" fill="#141833"/><rect x="12" y="10" width="2" height="1" fill="#141833"/></g><g class="s-happy"><rect x="5" y="9" width="1" height="1" fill="#141833"/><rect x="6" y="8" width="1" height="1" fill="#141833"/><rect x="7" y="8" width="1" height="1" fill="#141833"/><rect x="8" y="9" width="1" height="1" fill="#141833"/><rect x="11" y="9" width="1" height="1" fill="#141833"/><rect x="12" y="8" width="1" height="1" fill="#141833"/><rect x="13" y="8" width="1" height="1" fill="#141833"/><rect x="14" y="9" width="1" height="1" fill="#141833"/></g><g class="s-oh"><rect x="8" y="11" width="1" height="1" fill="#5B6CF5"/><rect x="11" y="11" width="1" height="1" fill="#5B6CF5"/><rect x="9" y="11" width="2" height="2" fill="#141833"/></g><g class="s-sweat"><rect x="19" y="3" width="1" height="1" fill="#1B2160"/><rect x="18" y="4" width="1" height="2" fill="#1B2160"/><rect x="20" y="4" width="1" height="2" fill="#1B2160"/><rect x="19" y="4" width="1" height="2" fill="#9ED8FF"/><rect x="19" y="6" width="1" height="1" fill="#1B2160"/></g></svg>
```

## FILE: templates/ask.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}Ask CyberShield{% endblock %}
{% macro bot_reply(r) %}
  <div class="msg bot">
    <span class="msg-av" aria-hidden="true"><svg viewBox="0 0 24 24"><path fill="var(--brand)" d="M12 2 4 5v6c0 5 3.4 9.7 8 11 4.6-1.3 8-6 8-11V5z"/><path fill="#FFFEFC" d="m10.5 15.5-3-3 1.4-1.4 1.6 1.6 4.6-4.6 1.4 1.4z"/></svg></span>
    <div class="msg-body">
      {% if not r.ok %}
        <p>{{ r.error }}</p>
      {% elif r.found %}
        <p class="msg-title">{{ r.title }}</p>
        <div class="say"><span class="say-lbl">Say it like this</span>{{ r.say }}</div>
        <div class="answer">{{ r.answer_html|safe }}</div>
        {% for c in r.code %}
          <div class="code-blk"><div class="code-file">{{ c.file }} · line {{ c.line }}</div><pre>{{ c.text }}</pre></div>
        {% endfor %}
        {% if r.page %}<p class="small"><a href="{{ url_for(r.page) }}">See it on the {{ r.page|capitalize }} page →</a></p>{% endif %}
      {% else %}
        <p>I don't have a checked answer for that yet. I only answer questions about <b>CyberShield</b>, so I won't guess.</p>
        <p class="small muted">Maybe you meant one of these:</p>
      {% endif %}
      {% if r.ok and r.related %}
        <div class="examples related">{% for q in r.related %}<button type="button" class="chip" data-ask="{{ q }}">{{ q }}</button>{% endfor %}</div>
      {% endif %}
    </div>
  </div>
{% endmacro %}
{% block content %}
<section class="ask-head">
  <p class="eyebrow">Offline answer bot</p>
  <h1>Ask CyberShield</h1>
  <p class="muted">Ask anything about this project: the algorithms, the rules, the results, the code. Every answer was
    checked against our own files, and code is shown straight from them. If it doesn't know, it says so.</p>
  <p class="privacy"><span class="dot"></span>{% if visitor %}Answered on the CyberShield laptop. Your questions are never saved.{% else %}Works offline. Your questions are not saved or sent anywhere.{% endif %}</p>
</section>

<section class="card chat">
  <button class="mascot-wrap" type="button" aria-label="Shieldy the mascot. Click for a safety tip.">
    <span class="bubble" aria-live="polite">Hi, I'm Shieldy! Ask me anything about CyberShield.</span>
    {% include "_shieldy.html" %}
  </button>
  <div id="chat-log" class="chat-log" aria-live="polite">
    <div class="msg bot">
      <span class="msg-av" aria-hidden="true"><svg viewBox="0 0 24 24"><path fill="var(--brand)" d="M12 2 4 5v6c0 5 3.4 9.7 8 11 4.6-1.3 8-6 8-11V5z"/><path fill="#FFFEFC" d="m10.5 15.5-3-3 1.4-1.4 1.6 1.6 4.6-4.6 1.4 1.4z"/></svg></span>
      <div class="msg-body">
        <p>Hi! I'm <b>Ask CyberShield</b>. Try one of these, or type your own question:</p>
        <div class="examples">{% for q in starters %}<button type="button" class="chip" data-ask="{{ q }}">{{ q }}</button>{% endfor %}</div>
      </div>
    </div>
    {% if reply %}
      <div class="msg user"><div class="msg-body">{{ reply.question or '' }}</div></div>
      {{ bot_reply(reply) }}
    {% endif %}
  </div>
  <form id="ask-form" class="input-row ask-row" method="post" action="{{ url_for('ask_submit') }}">
    <input type="text" id="q" name="q" maxlength="300" autocomplete="off" required
           placeholder="e.g. Which algorithm did you use?" aria-label="Your question">
    <button class="btn" type="submit">Ask</button>
  </form>
</section>
{% endblock %}
```

## FILE: templates/base.html
_Web page template_

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="referrer" content="same-origin">
  <title>{% block title %}CyberShield{% endblock %} · CyberShield</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath fill='%233F4FD8' d='M12 2 4 5v6c0 5 3.4 9.7 8 11 4.6-1.3 8-6 8-11V5z'/%3E%3Cpath fill='white' d='m10.5 15.5-3-3 1.4-1.4 1.6 1.6 4.6-4.6 1.4 1.4z'/%3E%3C/svg%3E">
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
  <header class="top">
    <div class="wrap">
      <a class="logo" href="{{ url_for('home') }}">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="var(--brand)" d="M12 2 4 5v6c0 5 3.4 9.7 8 11 4.6-1.3 8-6 8-11V5z"/><path fill="#FFFEFC" d="m10.5 15.5-3-3 1.4-1.4 1.6 1.6 4.6-4.6 1.4 1.4z"/></svg>
        CyberShield
      </a>
      {% set ep = request.endpoint %}
      <nav>
        <a href="{{ url_for('home') }}" class="{{ 'active' if ep in ('home','check','bulk') }}">Check link</a>
        <a href="{{ url_for('learn') }}" class="{{ 'active' if ep == 'learn' }}">Learn</a>
        <a href="{{ url_for('quiz') }}" class="{{ 'active' if ep in ('quiz','quiz_submit') }}">Quiz</a>
        <a href="{{ url_for('dashboard') }}" class="{{ 'active' if ep == 'dashboard' }}">Dashboard</a>
        <a href="{{ url_for('how') }}" class="{{ 'active' if ep == 'how' }}">How it works</a>
        <a href="{{ url_for('ask_page') }}" class="{{ 'active' if ep in ('ask_page','ask_submit') }}">Ask</a>
      </nav>
    </div>
  </header>
  {% if visitor %}
  <div class="visitor-note">Live demo running on the CyberShield team's laptop. Links you check are not saved.</div>
  {% endif %}
  <main>
    <div class="wrap">
      {% block content %}{% endblock %}
    </div>
  </main>
  <footer>
    <div class="wrap">
      <div class="foot-tip">
        <span class="foot-buddy" aria-hidden="true">{% include "_shieldy.html" %}</span>
        <p><b>Shieldy's tip:</b> {{ tip }}</p>
      </div>
      <p>CyberShield - Phishing URL Detection &amp; Cybersecurity Awareness System · Mini project, Dept. of CSE.
        Runs only on this computer. Links are never opened.</p>
    </div>
  </footer>
  <script src="{{ url_for('static', filename='app.js') }}"></script>
</body>
</html>
```

## FILE: templates/bulk.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}Bulk results{% endblock %}
{% block content %}
<h1>Checked {{ results|length }} links</h1>
<div class="grid four">
  <div class="card stat safe"><div class="num">{{ counts.safe }}</div><div class="lbl">looked safe</div></div>
  <div class="card stat warn"><div class="num">{{ counts.warn }}</div><div class="lbl">suspicious</div></div>
  <div class="card stat danger"><div class="num">{{ counts.danger }}</div><div class="lbl">likely phishing</div></div>
  <div class="card stat"><div class="num">{{ results|length - counts.safe - counts.warn - counts.danger }}</div><div class="lbl">not valid links</div></div>
</div>
<section class="card table-wrap">
  <table>
    <tr><th>Link</th><th>Real owner</th><th>Risk</th><th>Verdict</th><th>Main reason</th></tr>
    {% for r in results %}
      <tr>
        <td class="url">{{ r.url }}</td>
        {% if r.ok %}
          <td>{{ r.owner }}</td>
          <td>{{ r.risk }}%</td>
          <td><span class="badge {{ r.css }}">{{ r.verdict }}</span></td>
          <td class="small">{{ r.flags[0].title if r.flags else ('Official site' if r.trusted else 'No red flags') }}</td>
        {% else %}
          <td colspan="4"><span class="badge err">Skipped</span> <span class="small muted">{{ r.error }}</span></td>
        {% endif %}
      </tr>
    {% endfor %}
  </table>
</section>
<p><a class="btn" href="{{ url_for('home') }}">Check more</a></p>
{% endblock %}
```

## FILE: templates/dashboard.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}Dashboard{% endblock %}
{% block content %}
<h1>Dashboard</h1>
<p class="muted">Everything here is stored only on this laptop (instance/cybershield.db).</p>

{% set s = stats %}
{% set safe = s.by_verdict.get('Looks safe', 0) %}
{% set warn = s.by_verdict.get('Suspicious', 0) %}
{% set bad = s.by_verdict.get('Likely phishing', 0) %}
<section class="grid four">
  <div class="card stat"><div class="num">{{ s.total }}</div><div class="lbl">links checked</div></div>
  <div class="card stat danger"><div class="num">{{ bad }}</div><div class="lbl">phishing caught</div></div>
  <div class="card stat"><div class="num">{{ s.quiz_count }}</div><div class="lbl">quiz attempts</div></div>
  <div class="card stat"><div class="num">{{ s.quiz_avg }}%</div><div class="lbl">average quiz score</div></div>
</section>

<div class="grid two">
  <section class="card">
    <h2>Verdicts</h2>
    {% if s.total %}
      <div class="split" role="img" aria-label="{{ safe }} safe, {{ warn }} suspicious, {{ bad }} phishing">
        <div class="safe" style="width:{{ 100 * safe / s.total }}%"></div>
        <div class="warn" style="width:{{ 100 * warn / s.total }}%"></div>
        <div class="danger" style="width:{{ 100 * bad / s.total }}%"></div>
      </div>
      <p class="small"><span class="badge safe">Safe {{ safe }}</span> <span class="badge warn">Suspicious {{ warn }}</span> <span class="badge danger">Phishing {{ bad }}</span></p>
    {% else %}
      <p class="muted">No links checked yet. <a href="{{ url_for('home') }}">Check one</a>.</p>
    {% endif %}
  </section>
  <section class="card">
    <h2>Quiz leaderboard</h2>
    {% if s.quiz_top %}
      <table>
        <tr><th>#</th><th>Name</th><th>Score</th><th>When</th></tr>
        {% for q in s.quiz_top %}<tr><td>{{ loop.index }}</td><td>{{ q.name }}</td><td>{{ q.score }}/{{ q.total }}</td><td class="small muted">{{ q.created_at }}</td></tr>{% endfor %}
      </table>
    {% else %}<p class="muted">No quiz attempts yet. <a href="{{ url_for('quiz') }}">Take the quiz</a>.</p>{% endif %}
  </section>
</div>

<section class="card">
  <h2>Recent checks</h2>
  <p class="muted small">Links are shown as plain text on purpose, so nobody clicks a dangerous one by mistake.</p>
  {% if s.recent %}
  <div class="table-wrap">
    <table>
      <tr><th>Link</th><th>Owner</th><th>Risk</th><th>Verdict</th><th>When</th></tr>
      {% for c in s.recent %}
        <tr><td class="url">{{ c.url }}</td><td>{{ c.owner }}</td><td>{{ c.risk }}%</td>
          <td><span class="badge {{ 'safe' if c.verdict == 'Looks safe' else 'warn' if c.verdict == 'Suspicious' else 'danger' }}">{{ c.verdict }}</span></td>
          <td class="small muted">{{ c.created_at }}</td></tr>
      {% endfor %}
    </table>
  </div>
  {% else %}<p class="muted">Nothing yet.</p>{% endif %}
</section>

{% if m %}
<section class="card">
  <h2>Model report card</h2>
  <p class="muted">Tested on {{ "{:,}".format(m.test_size) }} websites the models had never seen. Full details on <a href="{{ url_for('how') }}">How it works</a>.</p>
  <div class="table-wrap">
    <table>
      <tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th><th>AUC</th></tr>
      {% for name, x in m.models.items() %}
        <tr><td>{{ name }}</td><td>{{ "%.1f"|format(x.accuracy*100) }}%</td><td>{{ "%.1f"|format(x.precision*100) }}%</td>
          <td>{{ "%.1f"|format(x.recall*100) }}%</td><td>{{ "%.1f"|format(x.f1*100) }}%</td><td>{{ "%.3f"|format(x.roc_auc) }}</td></tr>
      {% endfor %}
    </table>
  </div>
</section>
{% endif %}

<form method="post" action="{{ url_for('clear') }}" data-confirm="Delete all check history and quiz scores on this laptop?">
  <button class="btn ghost" type="submit">Clear history</button>
</form>
{% endblock %}
```

## FILE: templates/how.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}How it works{% endblock %}
{% block content %}
<h1>How CyberShield works</h1>
<p class="muted">A hybrid system: a machine learning model looks at the website name, expert rules look at the whole link,
  and both scores are combined. Every decision comes with reasons.</p>

<section class="card">
  <div class="flow">
    <div class="box">Link typed by user</div><span class="arrow">→</span>
    <div class="box">Split into parts</div><span class="arrow">→</span>
    <div class="box">AI models<br><span class="small">(website name)</span></div><span class="arrow">+</span>
    <div class="box">18 expert rules<br><span class="small">(whole link)</span></div><span class="arrow">→</span>
    <div class="box">Risk score + reasons</div><span class="arrow">→</span>
    <div class="box">Advice &amp; lessons</div>
  </div>
</section>

<section class="card">
  <h2>The steps</h2>
  <div class="steps">
    <div class="step"><div><b>Split the link.</b> Python's <code>urllib</code> splits it into protocol, sub-parts, the real owner
      (registered domain), path and extra data. The link is <b>never opened</b>.</div></div>
    <div class="step"><div><b>AI model A - Random Forest.</b> Turns the website name into 19 numbers (length, dots, hyphens, digits,
      how random the letters look, brand names, risky endings...). 120 decision trees vote.</div></div>
    <div class="step"><div><b>AI model B - Logistic Regression.</b> Looks at small letter patterns (2 to 5 letters, e.g. "secu", "-log", "xyz")
      using TF-IDF. Learns which patterns appear in scam names.</div></div>
    <div class="step"><div><b>Expert rules.</b> Checks things a security expert checks: IP address, '@' trick, look-alike spelling (edit distance and
      character swaps like 0→o), brand misuse, shortened links, redirects, .apk downloads, risky endings, free hosting, http, very long links.
      Each rule has a weight.</div></div>
    <div class="step"><div><b>Combine.</b> Rule score = 1 − (1−w₁)(1−w₂)... so each red flag adds risk.
      Final risk = 1 − (1 − 0.9 × AI) × (1 − rules). Known official sites (e.g. sbi.co.in) are capped low.
      Below {{ safe_limit }}% = Safe, {{ safe_limit }}–{{ phishing_limit - 1 }}% = Suspicious, {{ phishing_limit }}%+ = Phishing.</div></div>
    <div class="step"><div><b>Explain and teach.</b> Shows the link's parts, each red flag in plain English, what to do next, and links to the lessons and quiz.</div></div>
  </div>
</section>

{% if m %}
<section class="card">
  <h2>Dataset</h2>
  <p><b>{{ m.dataset }}</b> - {{ "{:,}".format(m.rows_in_file) }} real URLs. After cleaning (keeping only the website name and removing duplicates):
    <b>{{ "{:,}".format(m.unique_sites_used) }}</b> unique sites, {{ (m.phishing_share * 100)|round|int }}% phishing.</p>
  <p>Split: {{ "{:,}".format(m.train_size) }} for training, {{ "{:,}".format(m.test_size) }} for testing.
    Sites from the same owner are kept on the same side, so the test is fair.</p>
  <div class="callout">
    <b>The shortcut trap we avoided.</b> In the raw file, every real site starts with <code>https://www.</code> and has no path.
    A model that just checks this "shortcut" scores <b>{{ "%.1f"|format(m.shortcut_rule_accuracy * 100) }}%</b> on the file - but would be useless
    in real life (it would call <code>https://github.com/pallets/flask</code> phishing). So we train only on the website name, and handle
    the rest of the link with rules. Our accuracy is lower on paper but honest.
  </div>
</section>

<section class="card">
  <h2>Results on unseen websites</h2>
  <div class="table-wrap">
    <table>
      <tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th><th>AUC</th></tr>
      {% for name, x in m.models.items() %}
        <tr><td>{{ name }}</td><td>{{ "%.1f"|format(x.accuracy*100) }}%</td><td>{{ "%.1f"|format(x.precision*100) }}%</td>
          <td>{{ "%.1f"|format(x.recall*100) }}%</td><td>{{ "%.1f"|format(x.f1*100) }}%</td><td>{{ "%.3f"|format(x.roc_auc) }}</td></tr>
      {% endfor %}
    </table>
  </div>
  <p class="muted small" style="margin-top:10px"><b>Accuracy</b> = % of all sites judged correctly. <b>Precision</b> = when it says phishing, how often it is right.
    <b>Recall</b> = of all phishing sites, how many it caught. <b>F1</b> = balance of precision and recall. <b>AUC</b> = how well it ranks phishing above safe (1.0 = perfect).
    These numbers are for the AI on website names alone; the rules add extra protection on full links.</p>

  {% set e = m.models["CyberShield ensemble (average of both)"].confusion %}
  <h3 style="margin-top:16px">Confusion matrix (ensemble)</h3>
  <div class="cm">
    <div class="h"></div><div class="h">Predicted safe</div><div class="h">Predicted phishing</div>
    <div class="h">Really safe</div><div class="ok">{{ "{:,}".format(e.tn) }}</div><div class="bad">{{ "{:,}".format(e.fp) }}</div>
    <div class="h">Really phishing</div><div class="bad">{{ "{:,}".format(e.fn) }}</div><div class="ok">{{ "{:,}".format(e.tp) }}</div>
  </div>
</section>

<section class="card">
  <h2>Which clues matter most? (Random Forest)</h2>
  <div class="bars">
    {% set top = m.feature_importance[0].importance %}
    {% for f in m.feature_importance[:12] %}
      <div class="row"><span>{{ f.label }}</span>
        <div class="track"><div class="fill" style="width:{{ 100 * f.importance / top }}%"></div></div>
        <span class="v">{{ "%.1f"|format(f.importance * 100) }}%</span></div>
    {% endfor %}
  </div>
</section>
{% endif %}

<section class="card">
  <h2>Limits (be honest in the viva)</h2>
  <ul class="clean">
    <li>A phishing page hosted on a <b>hacked real website</b> has a normal-looking name. Name-based checks can't catch all of these.</li>
    <li>We don't open the page, so we can't see its content. This is safer and private, but gives less information.</li>
    <li>Brand and official-site lists are hand-made and cover common Indian and global brands only.</li>
    <li>Scammers change tricks; the model should be retrained with new data regularly.</li>
  </ul>
</section>

<section class="card">
  <h2>Tech stack</h2>
  <p>Python 3.13 · Flask (web) · scikit-learn (Random Forest, Logistic Regression, TF-IDF) · pandas · SQLite (history) · HTML/CSS/JS (no external libraries, works offline).</p>
</section>
{% endblock %}
```

## FILE: templates/index.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}Check a link{% endblock %}
{% block content %}
<section class="hero">
  <div>
    <p class="eyebrow">Phishing URL detection · Cyber awareness</p>
    <h1>Is this link safe to open?</h1>
    <p>Paste any link from an SMS, WhatsApp or email. CyberShield checks it with two machine learning models
      and 18 expert rules, then explains why it decided that.</p>
  </div>
  <div class="emblem" aria-hidden="true">
    <span class="r1"></span><span class="r2"></span><span class="disc"></span>
    <span class="core"><svg viewBox="0 0 24 24"><path fill="var(--brand)" d="M12 2 4 5v6c0 5 3.4 9.7 8 11 4.6-1.3 8-6 8-11V5z"/><path fill="#FFFEFC" d="m10.5 15.5-3-3 1.4-1.4 1.6 1.6 4.6-4.6 1.4 1.4z"/></svg></span>
  </div>
</section>

<section class="card checker">
  <button class="mascot-wrap" type="button" aria-label="Shieldy the mascot. Click for a safety tip.">
    <span class="bubble" aria-live="polite">Hi, I'm Shieldy! Click me for a safety tip.</span>
    {% include "_shieldy.html" %}
  </button>
  <div class="tabs" role="tablist">
    <button class="tab active" type="button" data-tab="one">One link</button>
    <button class="tab" type="button" data-tab="many">Many links</button>
  </div>

  <div data-panel="one">
    <form method="post" action="{{ url_for('check') }}">
      <div class="input-row">
        <input type="text" id="url" name="url" placeholder="e.g. http://sbi-kyc-update.xyz/verify"
               autocomplete="off" spellcheck="false" required autofocus>
        <button class="btn" type="submit">Check link</button>
      </div>
    </form>
    <div class="examples">
      <span class="muted small">Try:</span>
      <button class="chip" type="button" data-example="https://www.onlinesbi.sbi/">onlinesbi.sbi</button>
      <button class="chip" type="button" data-example="http://paypa1.com/login">paypa1.com/login</button>
      <button class="chip" type="button" data-example="https://www.google.com@login-check.ru/account">google.com@...</button>
      <button class="chip" type="button" data-example="https://secure-login.paypal.com.account-verify.top/webscr">paypal.com.account-verify.top</button>
      <button class="chip" type="button" data-example="https://download-sbi-yono.com/app/SBI_YONO.apk">fake .apk</button>
      <button class="chip" type="button" data-example="https://github.com/pallets/flask">github.com</button>
    </div>
  </div>

  <div data-panel="many" hidden>
    <form method="post" action="{{ url_for('bulk') }}">
      <textarea name="urls" placeholder="One link per line (up to 50)&#10;https://www.amazon.in/&#10;http://amaz0n-offers.in/claim-gift" required></textarea>
      <p style="margin-top:10px"><button class="btn" type="submit">Check all</button></p>
    </form>
  </div>

  <p class="privacy">
    <span class="dot" aria-hidden="true"></span>
    <span><b>Private:</b> CyberShield only reads the text of the link. It never opens the website{% if visitor %}, and links you check here are never saved.{% else %} and sends nothing to the internet.{% endif %}</span>
  </p>
</section>

<section class="grid four" style="margin-top:24px">
  <div class="card stat"><div class="num">{{ stats.total }}</div><div class="lbl">links checked</div></div>
  <div class="card stat safe"><div class="num">{{ stats.by_verdict.get('Looks safe', 0) }}</div><div class="lbl">looked safe</div></div>
  <div class="card stat warn"><div class="num">{{ stats.by_verdict.get('Suspicious', 0) }}</div><div class="lbl">suspicious</div></div>
  <div class="card stat danger"><div class="num">{{ stats.by_verdict.get('Likely phishing', 0) }}</div><div class="lbl">phishing caught</div></div>
</section>

<section class="grid three">
  <a class="card" href="{{ url_for('learn') }}" style="text-decoration:none;color:inherit">
    <p class="eyebrow">Learn</p>
    <h3>Spot scams yourself</h3>
    <p class="muted">Short lessons on fake links, UPI fraud, OTP scams, fake apps and what to do if you are scammed.</p>
  </a>
  <a class="card" href="{{ url_for('quiz') }}" style="text-decoration:none;color:inherit">
    <p class="eyebrow">Quiz</p>
    <h3>Test yourself</h3>
    <p class="muted">12-question quiz with explanations. Can you beat the top score?</p>
  </a>
  <a class="card" href="{{ url_for('how') }}" style="text-decoration:none;color:inherit">
    <p class="eyebrow">How it works</p>
    <h3>Inside the detector</h3>
    <p class="muted">The dataset, the two AI models, the expert rules and how they are combined.</p>
  </a>
</section>
{% endblock %}
```

## FILE: templates/learn.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}Learn{% endblock %}
{% block content %}
<h1>Cybersecurity awareness</h1>
<p class="muted">Phishing is when a scammer pretends to be someone you trust (bank, company, friend) to steal your
  password, OTP or money. Most attacks start with a link. These lessons take 5 minutes.</p>

<section class="card lesson">
  <h3><span class="icon">🔍</span> Lesson 1 - Find the real owner of any link</h3>
  <p>Look at the part <b>between <code>://</code> and the first single <code>/</code></b>. Read it <b>from the right</b>.
    The last two words (three for endings like <code>.co.in</code>) are the real owner. Everything to the left can be typed by anyone.</p>
  <div class="anatomy">
    <span>https://</span><span>sbi.co.in.secure-login.</span><span class="key">verify-account.xyz</span><span>/kyc/update</span>
  </div>
  <p>This link mentions <i>sbi.co.in</i>, but the real owner is <b>verify-account.xyz</b>. That is a scam.</p>
  <div class="compare">
    <div class="real"><b>Real</b><br><code>https://www.onlinesbi.sbi/</code><br><code>https://www.irctc.co.in/</code><br><code>https://accounts.google.com/</code></div>
    <div class="fake"><b>Fake</b><br><code>https://onlinesbi.sbi.kyc-help.in/</code><br><code>http://irctc-refund.online/</code><br><code>https://accounts.google.com.login.top/</code></div>
  </div>
</section>

<section class="card lesson">
  <h3><span class="icon">🔤</span> Lesson 2 - Spelling tricks (typosquatting)</h3>
  <ul class="clean">
    <li><b>Swapped look-alike characters:</b> <code>paypa1.com</code> (number 1), <code>g00gle.com</code> (zeros), <code>rnicrosoft.com</code> (r+n looks like m).</li>
    <li><b>One letter off:</b> <code>facebok.com</code>, <code>amazom.in</code>, <code>flipkartt.com</code>.</li>
    <li><b>Foreign letters:</b> <code>аpple.com</code> with a Russian "а" looks exactly the same. Browsers may show it as <code>xn--pple-43d.com</code>.</li>
    <li><b>Extra words:</b> <code>hdfc-netbanking-alert.com</code>, <code>instagram-verify-badge.com</code>. Brands don't add words like this.</li>
  </ul>
</section>

<section class="card lesson">
  <h3><span class="icon">🔒</span> Lesson 3 - The padlock myth</h3>
  <p><code>https</code> and the padlock mean the connection is <b>encrypted</b>. They do <b>not</b> mean the site is real.
    Free certificates mean most phishing sites now have a padlock too. Always check the owner name (Lesson 1).</p>
</section>

<div class="grid two">
  <section class="card lesson">
    <h3><span class="icon">💸</span> UPI &amp; payment scams</h3>
    <ul class="clean">
      <li>You <b>never</b> need your UPI PIN to <b>receive</b> money.</li>
      <li>"Scan this QR to get your refund" = you are sending money.</li>
      <li>Fake QR stickers on shops and parking meters ("quishing").</li>
      <li>"Sent by mistake, please return" - check your bank app first, not the SMS.</li>
    </ul>
  </section>
  <section class="card lesson">
    <h3><span class="icon">📞</span> OTP &amp; call scams (vishing)</h3>
    <ul class="clean">
      <li>No bank, courier, police or company asks for OTP. Ever.</li>
      <li>"Your account will be blocked today" - urgency is the trick.</li>
      <li>"Digital arrest" video calls are fake. Police don't arrest on video.</li>
      <li>Hang up and call the number printed on your card or official site.</li>
    </ul>
  </section>
  <section class="card lesson">
    <h3><span class="icon">📱</span> Fake apps (.apk files)</h3>
    <ul class="clean">
      <li>Links ending in <code>.apk</code> install apps outside the Play Store.</li>
      <li>Fake "KYC update", "electricity bill", "wedding invite" apps read your SMS and steal OTPs.</li>
      <li>Install apps only from Play Store / App Store.</li>
      <li>Never give an app "screen sharing" or "SMS" permission without a clear reason.</li>
    </ul>
  </section>
  <section class="card lesson">
    <h3><span class="icon">🎯</span> Spear phishing &amp; email</h3>
    <ul class="clean">
      <li>Targeted messages use your real name, college or company.</li>
      <li>Check the sender's email domain, not just the display name.</li>
      <li>Unexpected attachments (invoice.zip, salary.html) are red flags.</li>
      <li>Too good to be true? Free iPhone, job with ₹50,000/week, lottery - it's a scam.</li>
    </ul>
  </section>
</div>

<section class="card lesson">
  <h3><span class="icon">🛡️</span> 5 habits that stop most attacks</h3>
  <div class="grid three">
    <div><b>1. Pause</b><p class="muted small">Urgency is the scammer's weapon. Take 30 seconds.</p></div>
    <div><b>2. Type it yourself</b><p class="muted small">Open your bank's site or app directly, not from a link.</p></div>
    <div><b>3. Turn on 2FA</b><p class="muted small">A second code protects you even if your password leaks.</p></div>
    <div><b>4. Unique passwords</b><p class="muted small">Use a password manager or long passphrases. Never reuse.</p></div>
    <div><b>5. Update</b><p class="muted small">Keep phone, browser and apps updated - updates fix security holes.</p></div>
    <div><b>6. Check here</b><p class="muted small">Not sure? Paste the link into CyberShield first.</p></div>
  </div>
</section>

<section class="card callout danger">
  <h3>🚨 Got scammed? Act in the first hour</h3>
  <ul class="clean">
    <li>Call <b>1930</b> (National Cyber Crime Helpline) or report at <b>cybercrime.gov.in</b>.</li>
    <li>Call your bank to block the card / UPI and freeze transactions.</li>
    <li>Change the password of the hacked account and turn on 2FA.</li>
    <li>Keep screenshots of messages, links and transaction IDs as evidence.</li>
  </ul>
</section>

<p><a class="btn" href="{{ url_for('quiz') }}">Take the quiz →</a></p>
{% endblock %}
```

## FILE: templates/message.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}{{ title }}{% endblock %}
{% block content %}
<div class="card">
  <h1>{{ title }}</h1>
  <p>{{ text }}</p>
  <a class="btn" href="{{ url_for('home') }}">Go to home</a>
</div>
{% endblock %}
```

## FILE: templates/quiz.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}Quiz{% endblock %}
{% block content %}
<h1>Can you spot the scam?</h1>
<p class="muted">{{ questions|length }} questions. You'll see the right answers and explanations at the end.</p>

<form method="post" action="{{ url_for('quiz_submit') }}" id="quiz" data-total="{{ questions|length }}">
  <div class="progress">
    <div class="small muted"><span id="answered">0</span> / {{ questions|length }} answered</div>
    <div class="track"><div class="fill"></div></div>
  </div>

  <div class="card">
    <label for="name"><b>Your name</b> <span class="muted small">(optional, for the leaderboard on this laptop)</span></label>
    <input type="text" id="name" name="name" maxlength="40" placeholder="e.g. Sai" style="margin-top:8px">
  </div>

  {% for i, q in questions %}
    <div class="card q">
      <h3>{{ i + 1 }}. {{ q.q }}</h3>
      {% for c in q.choices %}
        <label class="opt">
          <input type="radio" name="q{{ i }}" value="{{ loop.index0 }}">
          <span>{{ c }}</span>
        </label>
      {% endfor %}
    </div>
  {% endfor %}
  <button class="btn" type="submit">Submit answers</button>
</form>
{% endblock %}
```

## FILE: templates/quiz_result.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}Quiz result{% endblock %}
{% block content %}
{% set pct = (100 * score / total)|round|int %}
<section class="card" style="text-align:center">
  <div class="score-big">{{ score }} / {{ total }}</div>
  <h2 style="margin-top:10px">
    {% if pct >= 90 %}Excellent, {{ name }}! You're a phishing expert. 🏆
    {% elif pct >= 70 %}Good job, {{ name }}! A few things to review.
    {% elif pct >= 50 %}Not bad, {{ name }}. Read the explanations below.
    {% else %}Scammers would find you an easy target, {{ name }}. Let's fix that!{% endif %}
  </h2>
  <p class="muted">Your score: {{ pct }}%</p>
  <p><a class="btn" href="{{ url_for('quiz') }}">Try again</a> <a class="btn ghost" href="{{ url_for('learn') }}">Read the lessons</a></p>
</section>

{% for q in review %}
  <div class="card q">
    <h3>{{ loop.index }}. {{ q.q }} {% if q.correct %}<span class="badge safe">Correct</span>{% else %}<span class="badge danger">{{ 'Wrong' if q.picked is not none else 'Skipped' }}</span>{% endif %}</h3>
    {% for c in q.choices %}
      <div class="opt {{ 'right' if loop.index0 == q.answer }}{{ ' wrong' if loop.index0 == q.picked and not q.correct }}">
        <span>{{ '✅' if loop.index0 == q.answer else ('❌' if loop.index0 == q.picked else '▫️') }}</span>
        <span>{{ c }}</span>
      </div>
    {% endfor %}
    <p class="muted small" style="margin:6px 0 0"><b>Why:</b> {{ q.why }}</p>
  </div>
{% endfor %}
{% endblock %}
```

## FILE: templates/result.html
_Web page template_

```html
{% extends "base.html" %}
{% block title %}Result{% endblock %}
{% block content %}
{% if not r.ok %}
  <div class="card">
    <h2>Can't check that</h2>
    <p>{{ r.error }}</p>
    <a class="btn" href="{{ url_for('home') }}">Try again</a>
  </div>
{% else %}
  <section class="verdict {{ r.css }} has-buddy">
    {% set say = {'safe': "Looks safe to me! Still, if in doubt, type the address yourself.",
                  'warn': "Hmm... I'm not sure about this one. Be careful!",
                  'danger': "Yikes! Don't open this link. It looks like a scam!"}[r.css] %}
    <button class="mascot-wrap mood-{{ r.css }}" type="button" data-say="{{ say }}"
            aria-label="Shieldy the mascot. Click for a safety tip.">
      <span class="bubble" aria-live="polite">{{ say }}</span>
      {% include "_shieldy.html" %}
    </button>
    <div class="gauge" aria-label="Risk {{ r.risk }} percent">
      <svg viewBox="0 0 120 120">
        <circle class="track" cx="60" cy="60" r="52" fill="none" stroke-width="12"/>
        <circle class="bar" data-risk="{{ r.risk }}" cx="60" cy="60" r="52" fill="none" stroke-width="12" stroke-linecap="round"/>
      </svg>
      <div class="val"><div><b>{{ r.risk }}%</b><span>risk</span></div></div>
    </div>
    <div>
      <h1>{{ r.verdict }}</h1>
      <p class="url">{{ r.url }}</p>
      <p style="margin:0">Real owner of this link: <b>{{ r.owner }}</b>
        {% if r.trusted %}<span class="badge safe">official site</span>{% endif %}</p>
    </div>
  </section>

  <section class="card">
    <h2>What should you do?</h2>
    <ul class="clean">{% for a in r.advice %}<li>{{ a }}</li>{% endfor %}</ul>
  </section>

  <section class="card">
    <h2>Read the link like an expert</h2>
    <p class="muted">The highlighted part is the real owner. Everything else can be made up by anyone.</p>
    <div class="anatomy">
      {% for a in r.anatomy %}<span class="{{ 'key' if a.key }}{{ ' bad' if a.bad }}" title="{{ a.part }}">{{ a.value }}</span>{% endfor %}
    </div>
    <div class="table-wrap">
      <table>
        <tr><th>Part</th><th>Value</th><th>What it means</th></tr>
        {% for a in r.anatomy %}
          <tr><td>{{ a.part }}</td><td class="url">{{ a.value }}</td><td>{{ a.role }}</td></tr>
        {% endfor %}
      </table>
    </div>
  </section>

  <div class="grid two">
    <section class="card">
      <h2>Red flags found ({{ r.flags|length }})</h2>
      {% if r.flags %}
        {% for f in r.flags %}
          <div class="flag {{ f.level }}">
            <span class="dot"></span>
            <div><b>{{ f.title }}</b><br><span class="muted small">{{ f.detail }}</span></div>
            <span class="w">+{{ (f.weight * 100)|round|int }}</span>
          </div>
        {% endfor %}
      {% else %}
        <p class="muted">None. The expert rules found nothing wrong.</p>
      {% endif %}
    </section>

    <section class="card">
      <h2>How the score was made</h2>
      <div class="bars">
        <div class="row"><span>AI model A<br><span class="muted small">Random Forest</span></span>
          <div class="track"><div class="fill" style="width:{{ r.ml_rf }}%"></div></div><span class="v">{{ r.ml_rf }}%</span></div>
        <div class="row"><span>AI model B<br><span class="muted small">Logistic Regression</span></span>
          <div class="track"><div class="fill" style="width:{{ r.ml_lr }}%"></div></div><span class="v">{{ r.ml_lr }}%</span></div>
        <div class="row"><span>Expert rules</span>
          <div class="track"><div class="fill warn" style="width:{{ r.rule_score }}%"></div></div><span class="v">{{ r.rule_score }}%</span></div>
        <div class="row"><b>Final risk</b>
          <div class="track"><div class="fill {{ r.css }}" style="width:{{ r.risk }}%"></div></div><span class="v"><b>{{ r.risk }}%</b></span></div>
      </div>
      <p class="muted small">Below {{ safe_limit }}% = Looks safe · {{ safe_limit }}-{{ phishing_limit - 1 }}% = Suspicious ·
        {{ phishing_limit }}%+ = Likely phishing. The AI looks only at the website name; the rules look at the whole link.</p>
      {% if r.good %}
        <h3 style="margin-top:14px">Good signs</h3>
        <ul class="clean good">{% for g in r.good %}<li>✅ {{ g }}</li>{% endfor %}</ul>
      {% endif %}
    </section>
  </div>

  <p><a class="btn" href="{{ url_for('home') }}">Check another link</a>
     <a class="btn ghost" href="{{ url_for('learn') }}">Learn the warning signs</a></p>
  <p class="muted small">No tool is 100% accurate. When in doubt, don't click - type the official address yourself.</p>
{% endif %}
{% endblock %}
```
