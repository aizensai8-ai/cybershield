"""
app.py - the CyberShield website (runs only on this laptop).

Start:  .\run.ps1   then open http://127.0.0.1:5000

Pages:
  /           check one link or many links
  /learn      awareness lessons
  /quiz       awareness quiz with score
  /dashboard  history, quiz scores and model accuracy report
  /how        how the system works (for the viva)
  /api/check  JSON API, e.g. for a future browser extension
"""

import json
import os
import random
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, url_for

import database
from detector import PHISHING_LIMIT, SAFE_LIMIT, analyze
from quiz_data import QUESTIONS

ROOT = Path(__file__).parent
app = Flask(__name__)
app.config["SECRET_KEY"] = os.urandom(32)       # random on each start, never stored
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024   # refuse huge form posts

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
            "phishing_limit": round(PHISHING_LIMIT * 100)}


@app.get("/")
def home():
    return render_template("index.html", stats=database.stats())


@app.post("/check")
def check():
    url = request.form.get("url", "")
    result = analyze(url)
    if result["ok"]:
        database.save_check(result)
    return render_template("result.html", r=result)


@app.post("/bulk")
def bulk():
    lines = [l.strip() for l in request.form.get("urls", "").splitlines() if l.strip()][:50]
    results = []
    for line in lines:
        r = analyze(line)
        if r["ok"]:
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
    name = request.form.get("name", "").strip()
    database.save_quiz(name, score, len(QUESTIONS))
    return render_template("quiz_result.html", review=review, score=score,
                           total=len(QUESTIONS), name=name or "You")


@app.get("/dashboard")
def dashboard():
    return render_template("dashboard.html", stats=database.stats(), m=load_metrics())


@app.post("/history/clear")
def clear():
    database.clear_history()
    return redirect(url_for("dashboard"))


@app.get("/how")
def how():
    return render_template("how.html", m=load_metrics())


@app.post("/api/check")
def api_check():
    data = request.get_json(silent=True) or {}
    result = analyze(str(data.get("url", "")))
    if not result["ok"]:
        return jsonify(result), 400
    return jsonify(result)


@app.errorhandler(404)
def not_found(_):
    return render_template("message.html", title="Page not found",
                           text="That page doesn't exist."), 404


@app.errorhandler(413)
def too_big(_):
    return render_template("message.html", title="Too much text",
                           text="Please paste fewer links (max 50 at a time)."), 413


database.init_db()

if __name__ == "__main__":
    # 127.0.0.1 = only this laptop can open the site. Not visible on Wi-Fi.
    app.run(host="127.0.0.1", port=5000, debug=False)
