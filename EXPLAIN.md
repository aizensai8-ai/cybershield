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
- It holds about 75 **checked answers** (with about 460 example questions), written from this file and the code. Each has a "Say it like this" line to say out loud.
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
