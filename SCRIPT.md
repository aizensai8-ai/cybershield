# CyberShield: what to say on each slide

Two speakers. Decide who is who and write your names here:

- **Speaker 1:** ____________  (slides 1–13: the problem, why it matters, what is unique and our design)
- **Speaker 2:** ____________  (slides 14–29: how a link is checked, the modules, the working app, results and the end)

Total about 18 minutes 35 seconds. Speak slowly; it is fine to go a little over.
The same words are in each slide's speaker notes, so you can see them in presenter view.

**Tips**
- Don't read from the slide. Look at the judges, then glance at the slide to point at something.
- Learn the 4 numbers by heart: **88.0%** accuracy, **94.7%** precision, **42,442** unseen websites, **18** expert rules.
- If you forget a line, say what the slide shows in your own words. That is enough.
- For questions, both of you answer. EXPLAIN.md section 7 has the likely viva questions.
- If a judge asks something you don't know, say: "We didn't test that, but here is how we would check it…" Never guess a number.

## Slide 1: Cover
**Speaker 1** · about 30 sec

Good morning, respected judges and our guide Prof. Sumarani H. We are Shashanth, Nikith, Pavan and Saikiran from the Department of CSE. Our mini project is CyberShield: Phishing URL Detection and Cybersecurity Awareness System. In one line: CyberShield checks whether a link is safe before you open it, tells you why, and teaches people to spot scams themselves.

## Slide 2: Table of Contents
**Speaker 1** · about 15 sec

This is the flow of our presentation. First the problem and what exists today, then our system and how we built it, then the working app, our results, and finally the limits and future work.

## Slide 3: Abstract
**Speaker 1** · about 45 sec

Scam links reach people through SMS, WhatsApp and email. Browsers warn only about sites that are already on a blacklist, and only after the link is opened. CyberShield is a web application built with Python, Flask, scikit-learn and SQLite. Two machine learning models judge the website name, and 18 expert rules check the whole link. Together they give one risk score and a verdict: Looks safe, Suspicious or Likely phishing, with the reasons. On 42,442 websites the models never saw, we get 88% accuracy and 94.7% precision.

## Slide 4: Introduction
**Speaker 1** · about 45 sec

Phishing means a scammer pretends to be a bank, a company or a person to steal passwords, OTPs or money. Most attacks start with a link. Look at this one: it starts with paypal.com, so it looks like PayPal. But the part someone actually bought is the highlighted part, account-verify.top. Everything before it can be typed by anyone. Finding this real owner is the key skill. CyberShield does it automatically, and teaches users to do it themselves.

## Slide 5: Problem Statement
**Speaker 1** · about 40 sec

Our problem in one sentence is on the left: nothing checks a WhatsApp or SMS link before you open it and tells you why it is dangerous. People click fake links that look like their bank or UPI app. New scam sites appear every few minutes, before any blacklist knows them. Browser warnings come only after opening, and they don't explain why. And most people cannot read a link to find its real owner.

## Slide 6: Why It Matters
**Speaker 1** · about 50 sec

This is not a small problem. According to Home Ministry replies in Parliament, Indians lost about 22,495 crore rupees to cyber fraud in 2025 alone, from about 24 lakh complaints. Senior citizens and women lost over 7,700 crore of that. Here is one real case from 2025: in Hingoli, Maharashtra, a government employee opened a wedding card sent on WhatsApp. It was really an .apk app, and about 1.9 lakh rupees left the account within hours. CyberShield flags exactly this kind of .apk link. And the cost is not only money: police have linked harassment by illegal loan apps to suicides. That is why we built a tool that warns people before they click. If anyone is cheated, the helpline is 1930.

## Slide 7: Objectives
**Speaker 1** · about 40 sec

We set six objectives. One, detect: check a link without opening it. Two, train honestly: use a large real dataset and report the true accuracy. Three, add expert rules for tricks like look-alike spelling and fake apps. Four, explain: one risk score with reasons and advice. Five, teach users through lessons and a quiz. And six, stay private: everything runs on the laptop.

## Slide 8: Existing System
**Speaker 1** · about 45 sec

Today people either judge a link by eye, which fails for look-alikes like paypa1.com with the number one, or they rely on browser blacklists like Google Safe Browsing. Blacklists block only sites that were already reported, so brand-new scam sites get through. The warning appears only after opening, and just says 'Deceptive site ahead'. Links in SMS and WhatsApp are not checked at all. And many ML projects claim 99% by learning a dataset shortcut that fails on real links. To be fair, for well-known scam sites browsers have far more data than us. Our gap is new sites, before opening, with reasons.

## Slide 9: Proposed System
**Speaker 1** · about 40 sec

Our proposed system answers each of those gaps. It checks before you click: it only reads the text of the link and never opens the page. Two ML models judge the website name, and 18 expert rules check the whole link. The user gets one clear verdict with the real owner, every red flag and advice. Awareness is built in through lessons, a quiz and tips from our mascot Shieldy. And it is private by design: history stays in a local SQLite file.

## Slide 10: What Makes CyberShield Unique
**Speaker 1** · about 50 sec

So what is unique about CyberShield? We compared it with what people use today. A browser warns only when you open a site, mostly from a list. VirusTotal can check a link first, but it shows technical engine results, and the links you submit are shared with its partners. Paid antivirus costs about 1,199 to 3,499 rupees in the first year and checks in the cloud. None of them explain the real owner and every red flag in plain words, none teach you through lessons and a quiz, and none are made for Indian scams like SBI, UPI, KYC and fake .apk apps. CyberShield does all of these, for free, and the link never leaves your laptop. We did not find a free tool that does all of these together.

## Slide 11: System Architecture
**Speaker 1** · about 40 sec

CyberShield is a client-server system. The frontend is HTML, CSS and JavaScript pages. The backend is Python with Flask: it receives the link and runs every check. URL analysis uses Python's urllib to split the link and find the real owner. The machine learning part and the expert rules each give a score. The result is one risk score with reasons. SQLite stores the history and quiz scores, and there is also a JSON API, /api/check, for other apps.

## Slide 12: Architecture Diagram
**Speaker 1** · about 35 sec

Here is the same thing as a flow. The user pastes a link into the frontend. The Flask backend sends it to three parts: the URL splitter, the two ML models and the expert rules. Their results are combined into the risk score and verdict, shown in orange at the bottom. Every check is also saved in the SQLite database for the dashboard.

## Slide 13: Technologies Used
**Speaker 1** · about 30 sec

We used Python 3.13 as the language, Flask for the web server, and scikit-learn for Random Forest, Logistic Regression and TF-IDF. pandas and NumPy were used to clean the data and build features, SQLite for storage, and plain HTML, CSS and JavaScript for the pages and the mascot. Our dataset is the PhiUSIIL Phishing URL Dataset from UCI, with 235,795 real URLs. Everything is free and open source, and nothing is loaded from the internet while it runs. Now my teammate will explain how a link is checked, step by step, and show the working app.

---

**Handover:** Speaker 1 ends slide 13 with "Now my teammate will explain how a link is checked, step by step, and show the working app."

## Slide 14: System Implementation
**Speaker 2** · about 50 sec

Thank you. This is what happens when a user checks a link. One, the user enters one link or many. Two, urllib splits it into protocol, sub-parts, real owner and path. Three, the two ML models score the website name. Four, the 18 rules check the whole link. Five, we combine them: risk equals 1 minus, 1 minus 0.9 times the AI score, times 1 minus the rule score. So each red flag adds risk, but it never goes above 100%. Below 35% is Looks safe, 35 to 64% is Suspicious, and 65% and above is Likely phishing. Six, the result is shown and saved.

## Slide 15: Modules of the System (1 to 3)
**Speaker 2** · about 50 sec

Our system has six modules. Module one, URL analysis, splits the link and finds the real owner. It also handles Indian endings like .co.in, where the owner is the last three parts. Module two is machine learning. A Random Forest of 120 decision trees looks at 19 features of the website name, like length, hyphens, digits and how random the letters are. A Logistic Regression looks at small letter patterns of 2 to 5 characters using TF-IDF. We average the two scores. Module three is the expert rules: 18 weighted checks, like an IP address instead of a name, the @ trick, look-alike spelling, brand misuse, short links and .apk files.

## Slide 16: Modules of the System (4 to 6)
**Speaker 2** · about 35 sec

Module four combines the ML and rule scores into one percentage and verdict, and shows the real owner, every red flag, advice and the 1930 cyber-fraud helpline. Module five is awareness: lessons on fake links, UPI and OTP scams and fake apps, plus a 12-question quiz with explanations. Module six is the dashboard, which shows the check history, the verdict split and the quiz leaderboard.

## Slide 17: Screenshots 1 and 2
**Speaker 2** · about 35 sec

This is our home page. You paste any link and click Check link, and there are example links to try. On the right is the result for the fake PayPal link: 96% risk, Likely phishing. It shows the real owner, account-verify.top, tells you what to do, and our mascot Shieldy looks worried.

## Slide 18: Screenshots 3 and 4
**Speaker 2** · about 35 sec

Here is a safe result: the real SBI site, onlinesbi.sbi, gets 10% risk and is marked as an official site. On the right, the many-links check: we pasted five links at once. paypa1.com is caught as a look-alike, the fake SBI KYC link is caught, and bit.ly is Suspicious because a short link hides where it goes.

## Slide 19: Screenshots 5 and 6
**Speaker 2** · about 30 sec

This is the awareness part. The Learn page teaches, for example, how to find the real owner of any link, with real and fake examples side by side. On the right is the quiz: 12 real-life questions. After you submit, every answer is explained.

## Slide 20: Screenshots 7 and 8
**Speaker 2** · about 30 sec

The dashboard shows how many links were checked, how many phishing links were caught, recent checks and the quiz leaderboard. It is all stored only on the laptop, and links are shown as plain text so nobody clicks a dangerous one by mistake. The How it works page explains the whole method inside the app.

## Slide 21: Results and Discussion (table)
**Speaker 2** · about 50 sec

We tested the models on 42,442 websites they never saw during training. Random Forest got 86.5% accuracy, Logistic Regression 87.2%, and averaging both, the ensemble we use, got 88.0%. The most important number here is precision, 94.7%: on this test, when the models say phishing, they are almost always right. On live links we saw more false alarms, which we will show you. Recall is 70.7%, because these numbers use the website name alone. We also tried Gradient Boosting, but it gave no gain, so we kept the simpler models.

## Slide 22: Results and Discussion (findings)
**Speaker 2** · about 45 sec

One finding matters a lot. In the raw dataset, every real URL starts with https://www. So a one-line rule scores 99% on that file, but it fails in real life. Many projects report 99% because of this. We removed the shortcut, so our 88% is an honest number. On full links the expert rules help too: all 13 test scam links are caught and all 12 real sites are judged safe. And 36 automatic tests pass, including security checks.

## Slide 23: Results: Test on Live Links
**Speaker 2** · about 50 sec

Our first test used websites from the dataset. So we also tested the full system, the models plus the rules, on live links. We took 299 phishing links that were active on the day of the test, from the OpenPhish feed, and 1,000 popular real websites from the Tranco list, leaving out every name that was in our training data. The full system caught 97% of the live scam links as Likely phishing, and missed only 7. But it was too cautious with real sites: 9% were wrongly called phishing, and 23% were marked Suspicious. Most false alarms were companies' own service addresses, like googleapis.com, which mention Google but are not on our small official list. The fix is a bigger official list. We are showing this honestly instead of hiding it.

## Slide 24: Advantages (1 to 3)
**Speaker 2** · about 30 sec

Our first three advantages. It checks before you click, so the attack stops before any page loads. It catches new scam sites by their pattern, not by a blacklist. And it explains every decision, so users learn why a link is dangerous.

## Slide 25: Advantages (4 to 6)
**Speaker 2** · about 30 sec

Next, it builds awareness, and it is made for India: SBI, UPI and KYC tricks and the 1930 helpline. It is private and works offline: the link is only read as text, never opened and never sent anywhere. And it is free and simple, and works on a computer or a phone screen.

## Slide 26: Limitations
**Speaker 2** · about 40 sec

We want to be honest about the limits. Phishing pages on hacked real websites have normal names, so the name alone cannot catch all of them. Because we never open the link, we don't read the page content. In our live test, 9% of popular real sites got a false alarm. Our brand and official-site lists are hand-made. And new tricks keep appearing, so the models must be retrained.

## Slide 27: Future Enhancements (1 to 3)
**Speaker 2** · about 30 sec

Each limit leads to a future step. First, a browser extension that warns before a page opens. Our /api/check already exists, so this is the easiest next step. Second, checking page content safely inside a sandbox. Third, retraining automatically with live phishing feeds.

## Slide 28: Future Enhancements (4 to 6)
**Speaker 2** · about 25 sec

Most scam links arrive on phones, so next comes a WhatsApp and Telegram bot where you forward a link and get the verdict in the chat, lessons in Kannada and Hindi, and a mobile app.

## Slide 29: Conclusion
**Speaker 2** · about 35 sec

To conclude: CyberShield gets 88.0% accuracy and 94.7% precision on 42,442 unseen websites, using 18 expert rules alongside two ML models. It checks a link before it is opened and explains every verdict. On 299 live scam links the full system caught 97%, and we report its false alarms honestly. It teaches users while keeping everything on the laptop. We don't replace the browser. We add a simple, private and explainable layer of protection before it.

## Slide 30: Thank you
**Speaker 2** · about 10 sec

Thank you for your time, and thank you to our guide, Prof. Sumarani H. We are happy to answer your questions.

---

# 10-minute version (use this if the judges give you about 10 minutes)

Same deck and the same two speakers. **Say** = say it fully. **One line** = say this one sentence and click on. **Skip** = just click past.
Estimated time: about 7 min 9 s of talking (Speaker 1 about 3 min 4 s, Speaker 2 about 4 min 5 s), which leaves room for clicks and a short demo.
If they give you only 5 minutes, say just the **Say** slides from 1, 4, 6, 10, 21, 23 and 29.

**1. Cover** · Speaker 1 · Say · about 20 sec

Good morning. We are Shashanth, Nikith, Pavan and Saikiran, guided by Prof. Sumarani H. Our project is CyberShield: it checks whether a link is safe before you open it, explains why, and teaches people to spot scams.

**2. Table of Contents** · Speaker 1 · Skip (just click)

**3. Abstract** · Speaker 1 · One line · about 12 sec

In short: two ML models and 18 expert rules give one risk score with reasons, without ever opening the link.

**4. Introduction** · Speaker 1 · Say · about 18 sec

Look at this link. It starts with paypal.com, but the real owner is account-verify.top, the part someone actually bought. Finding the real owner is the key skill, and CyberShield does it automatically.

**5. Problem Statement** · Speaker 1 · Say · about 17 sec

The gap: nothing checks a WhatsApp or SMS link before you open it and tells you why it is dangerous. Blacklists miss new sites, and browser warnings come only after opening.

**6. Why It Matters** · Speaker 1 · Say · about 25 sec

And it is serious. About 22,495 crore rupees was lost to cyber fraud in India in 2025, from about 24 lakh complaints. In Hingoli, a fake WhatsApp wedding card, really an .apk app, took 1.9 lakh rupees within hours. Police have even linked illegal loan-app harassment to suicides.

**7. Objectives** · Speaker 1 · One line · about 9 sec

Our six objectives: detect, train honestly, add rules, explain, teach, and stay private.

**8. Existing System** · Speaker 1 · One line · about 11 sec

Today people rely on their eyes or on browser blacklists, which miss new sites and explain nothing.

**9. Proposed System** · Speaker 1 · One line · about 10 sec

Our system checks before you click, explains every verdict, teaches, and stays on the laptop.

**10. What Makes CyberShield Unique** · Speaker 1 · Say · about 26 sec

Compared with browser warnings, VirusTotal and paid antivirus, only CyberShield explains the real owner and every red flag, teaches with lessons and a quiz, focuses on Indian scams, keeps the link on your laptop, and is free. We did not find a free tool that does all of these together.

**11. System Architecture** · Speaker 1 · One line · about 9 sec

It is a client-server app: HTML pages, a Flask backend and an SQLite database.

**12. Architecture Diagram** · Speaker 1 · Say · about 13 sec

Every link goes through three parts: the URL splitter, two ML models and 18 rules. Their scores become one risk score and verdict.

**13. Technologies Used** · Speaker 1 · One line · about 11 sec

We built it with Python, Flask, scikit-learn and SQLite, trained on 235,795 real URLs. Over to my teammate.

**14. System Implementation** · Speaker 2 · Say · about 20 sec

Thank you. The models score the website name, the rules check the whole link, and we combine them into one risk. Below 35% is Looks safe, 35 to 64 is Suspicious, and 65 and above is Likely phishing.

**15. Modules of the System (1 to 3)** · Speaker 2 · One line · about 14 sec

Random Forest uses 19 features of the name, Logistic Regression uses letter patterns, and 18 rules catch tricks like look-alike spelling and .apk files.

**16. Modules of the System (4 to 6)** · Speaker 2 · One line · about 10 sec

On top of that: the risk score with advice, lessons and a quiz, and a dashboard.

**17. Screenshots 1 and 2** · Speaker 2 · Say · about 73 sec

[If a live demo is allowed, do it here in 60 seconds: check paypal.com.account-verify.top and show the risk and real owner, then onlinesbi.sbi as safe. If not, show slides 17 to 20 for about 15 seconds each.] Here is the home page, and the fake PayPal link at 96% risk with the real owner shown.

**18. Screenshots 3 and 4** · Speaker 2 · One line · about 10 sec

The real SBI site is marked safe, and many links can be checked at once.

**19. Screenshots 5 and 6** · Speaker 2 · One line · about 6 sec

These are the lessons and the quiz.

**20. Screenshots 7 and 8** · Speaker 2 · Skip (just click)

**21. Results and Discussion (table)** · Speaker 2 · Say · about 11 sec

On 42,442 websites the models never saw, using both models together, we get 88.0% accuracy and 94.7% precision.

**22. Results and Discussion (findings)** · Speaker 2 · Say · about 13 sec

Many projects report 99%, because every real URL in this dataset starts with https://www. We removed that shortcut, so our number is honest.

**23. Results: Test on Live Links** · Speaker 2 · Say · about 22 sec

We also tested the full system on live links. It caught 97% of 299 live scam links. But 9% of popular real sites got a false alarm, mostly companies' own service addresses like googleapis.com. The fix is a bigger official list.

**24. Advantages (1 to 3)** · Speaker 2 · One line · about 11 sec

Main advantages: it checks before you click, catches new sites, explains, teaches, stays private and is free.

**25. Advantages (4 to 6)** · Speaker 2 · Skip (just click)

**26. Limitations** · Speaker 2 · One line · about 11 sec

Our limits: hacked real sites, no page-content check, the false alarms, hand-made lists, and the need to retrain.

**27. Future Enhancements (1 to 3)** · Speaker 2 · One line · about 11 sec

Next steps: a browser extension using our API, live phishing feeds, and a WhatsApp bot and mobile app.

**28. Future Enhancements (4 to 6)** · Speaker 2 · Skip (just click)

**29. Conclusion** · Speaker 2 · Say · about 17 sec

To conclude: CyberShield checks a link before it is opened, explains every verdict and teaches users, all privately on the laptop. We add a layer of protection before the browser.

**30. Thank you** · Speaker 2 · Say · about 7 sec

Thank you. We are happy to answer your questions.
