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
