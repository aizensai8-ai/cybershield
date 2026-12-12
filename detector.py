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
