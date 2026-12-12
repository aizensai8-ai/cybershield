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
